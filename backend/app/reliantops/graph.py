"""Static service call graph from trace spans (see graph_rule_v1.md)."""

from __future__ import annotations

import json
from collections import Counter, deque
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc

from reliantops.windows import PRE_SECONDS

MIN_SUPPORT = 0.5  # fixed in advance, not tuned


@dataclass(frozen=True)
class CaseEdges:
    edges: dict[tuple[str, str], int]  # (caller, callee) -> child spans
    services: frozenset[str]
    children: int  # pre-window spans that name a parent
    resolved: int  # of those, parent found in the file


@dataclass(frozen=True)
class EdgeStats:
    calls: int
    cases: int


@dataclass(frozen=True)
class ServiceGraph:
    nodes: tuple[str, ...]
    edges: dict[tuple[str, str], EdgeStats]
    n_cases: int


def case_edges(table: pa.Table, inject_time: int) -> CaseEdges:
    """Cross-service edges from the pre-injection window of one case.

    The table needs traceID, spanID, parentSpanID, serviceName and
    startTimeMillis. Parents are looked up in the whole file (a parent may
    start before the window); only the child spans are limited to the window.
    """
    seconds = table["startTimeMillis"].to_numpy() // 1000
    in_window = (seconds >= inject_time - PRE_SECONDS) & (seconds < inject_time)
    window = table.filter(pa.array(in_window))

    children = window.filter(pc.is_valid(window["parentSpanID"])).select(
        ["traceID", "parentSpanID", "serviceName"]
    )
    parents = table.select(["traceID", "spanID", "serviceName"]).rename_columns(
        ["traceID", "spanID", "parent_service"]
    )
    joined = children.join(
        parents,
        keys=["traceID", "parentSpanID"],
        right_keys=["traceID", "spanID"],
        join_type="inner",
    )
    cross = joined.filter(
        pc.not_equal(joined["parent_service"], joined["serviceName"])
    )
    counted = cross.group_by(["parent_service", "serviceName"]).aggregate(
        [([], "count_all")]
    )
    edges = {
        (row["parent_service"], row["serviceName"]): row["count_all"]
        for row in counted.to_pylist()
    }
    services = frozenset(pc.unique(window["serviceName"]).to_pylist()) - {None}
    return CaseEdges(edges, services, children.num_rows, joined.num_rows)


def build_graph(
    cases: Sequence[CaseEdges], min_support: float = MIN_SUPPORT
) -> ServiceGraph:
    """Keep edges supported by at least min_support of the cases."""
    if not cases:
        raise ValueError("no cases to build a graph from")
    calls: Counter = Counter()
    support: Counter = Counter()
    for case in cases:
        for edge, count in case.edges.items():
            calls[edge] += count
            support[edge] += 1

    needed = min_support * len(cases)
    edges = {
        edge: EdgeStats(calls[edge], support[edge])
        for edge in sorted(calls)
        if support[edge] >= needed
    }
    nodes = tuple(sorted(set().union(*(case.services for case in cases))))
    return ServiceGraph(nodes, edges, len(cases))

def load_graph(path: str | Path) -> ServiceGraph:
    """Read a graph written by scripts/build_graph.py."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    edges = {
        (e["caller"], e["callee"]): EdgeStats(e["calls"], e["cases"])
        for e in data["edges"]
    }
    return ServiceGraph(tuple(data["nodes"]), edges, data["n_cases"])


def _require(graph: ServiceGraph, service: str) -> None:
    # Services outside the graph (databases, services without traces) must be
    # handled by the caller; failing loudly avoids confusing "not in the
    # graph" with "unreachable".
    if service not in graph.nodes:
        raise ValueError(f"service not in graph: {service!r}")


def callees(graph: ServiceGraph, service: str) -> tuple[str, ...]:
    _require(graph, service)
    return tuple(sorted(b for a, b in graph.edges if a == service))


def callers(graph: ServiceGraph, service: str) -> tuple[str, ...]:
    _require(graph, service)
    return tuple(sorted(a for a, b in graph.edges if b == service))


def hop_distance(
    graph: ServiceGraph, source: str, target: str, directed: bool = False
) -> int | None:
    """Fewest edges from source to target; None if there is no path.

    directed=True follows caller -> callee edges only; otherwise edges are
    followed in both directions.
    """
    _require(graph, source)
    _require(graph, target)
    if source == target:
        return 0
    neighbours: dict[str, set[str]] = {}
    for caller, callee in graph.edges:
        neighbours.setdefault(caller, set()).add(callee)
        if not directed:
            neighbours.setdefault(callee, set()).add(caller)

    seen = {source}
    queue = deque([(source, 0)])
    while queue:
        node, distance = queue.popleft()
        for following in sorted(neighbours.get(node, ())):
            if following == target:
                return distance + 1
            if following not in seen:
                seen.add(following)
                queue.append((following, distance + 1))
    return None