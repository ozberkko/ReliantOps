"""Static service call graph from trace spans (see graph_rule_v1.md)."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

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