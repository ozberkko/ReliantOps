"""Tests for the service call graph."""

from pathlib import Path

import pyarrow as pa
import pytest
from reliantops.graph import (
    CaseEdges,
    EdgeStats,
    ServiceGraph,
    build_graph,
    callees,
    callers,
    case_edges,
    hop_distance,
    load_graph,
)

T0 = 10_000  # pre window: [9280, 10000)


def spans(rows):
    """rows: (trace, span, parent, service, start second)."""
    return pa.table(
        {
            "traceID": pa.array([r[0] for r in rows], pa.string()),
            "spanID": pa.array([r[1] for r in rows], pa.string()),
            "parentSpanID": pa.array([r[2] for r in rows], pa.string()),
            "serviceName": pa.array([r[3] for r in rows], pa.string()),
            "startTimeMillis": pa.array([r[4] * 1000 for r in rows], pa.int64()),
        }
    )


def test_only_pre_window_children_are_counted() -> None:
    result = case_edges(
        spans(
            [
                ("t1", "p1", None, "a", 9300),
                ("t1", "c1", "p1", "b", 9301),
                ("t2", "p2", None, "a", 9000),
                ("t2", "c2", "p2", "b", 9005),
                ("t3", "p3", None, "a", 10_001),
                ("t3", "c3", "p3", "b", 10_002),
            ]
        ),
        T0,
    )
    assert result.edges == {("a", "b"): 1}
    assert result.services == {"a", "b"}
    assert (result.children, result.resolved) == (1, 1)


def test_same_service_calls_make_no_edge() -> None:
    result = case_edges(
        spans([("t1", "p1", None, "a", 9300), ("t1", "c1", "p1", "a", 9301)]), T0
    )
    assert result.edges == {}
    assert (result.children, result.resolved) == (1, 1)


def test_parent_before_the_window_still_resolves() -> None:
    result = case_edges(
        spans([("t1", "p1", None, "a", 9200), ("t1", "c1", "p1", "b", 9300)]), T0
    )
    assert result.edges == {("a", "b"): 1}


def test_missing_parent_and_other_trace_do_not_resolve() -> None:
    result = case_edges(
        spans(
            [
                ("t1", "c1", "missing", "b", 9300),
                ("t1", "p1", None, "a", 9300),
                ("t2", "c2", "p1", "b", 9301),
            ]
        ),
        T0,
    )
    assert result.edges == {}
    assert (result.children, result.resolved) == (2, 0)


def ce(edges: dict, services: set | None = None) -> CaseEdges:
    seen = services or {s for edge in edges for s in edge}
    return CaseEdges(edges, frozenset(seen), 0, 0)


def test_edges_need_half_of_the_cases() -> None:
    graph = build_graph(
        [
            ce({("a", "b"): 10}),
            ce({("a", "b"): 5, ("a", "c"): 1}),
            ce({}, {"a", "b", "c"}),
            ce({("a", "b"): 1}),
        ]
    )
    assert graph.edges == {("a", "b"): EdgeStats(16, 3)}
    assert graph.nodes == ("a", "b", "c")
    assert graph.n_cases == 4


def test_support_boundary_and_empty_input() -> None:
    exactly_half = [ce({("a", "b"): 1})] * 2 + [ce({}, {"a", "b"})] * 2
    assert ("a", "b") in build_graph(exactly_half).edges
    one_of_four = [ce({("a", "b"): 1})] + [ce({}, {"a", "b"})] * 3
    assert build_graph(one_of_four).edges == {}
    with pytest.raises(ValueError):
        build_graph([])

def small() -> ServiceGraph:
    edges = {
        ("a", "b"): EdgeStats(1, 1),
        ("b", "c"): EdgeStats(1, 1),
        ("d", "c"): EdgeStats(1, 1),
    }
    return ServiceGraph(("a", "b", "c", "d", "e"), edges, 1)


def test_neighbours() -> None:
    graph = small()
    assert callees(graph, "b") == ("c",)
    assert callers(graph, "c") == ("b", "d")
    assert callees(graph, "e") == ()


def test_hop_distance_directed_and_undirected() -> None:
    graph = small()
    assert hop_distance(graph, "a", "a") == 0
    assert hop_distance(graph, "a", "c") == 2
    assert hop_distance(graph, "a", "d") == 3
    assert hop_distance(graph, "a", "d", directed=True) is None
    assert hop_distance(graph, "c", "a") == 2
    assert hop_distance(graph, "c", "a", directed=True) is None
    assert hop_distance(graph, "a", "e") is None


def test_unknown_service_raises() -> None:
    with pytest.raises(ValueError):
        hop_distance(small(), "a", "ts-news-service")
    with pytest.raises(ValueError):
        callers(small(), "missing")


def test_frozen_graph_file_is_consistent() -> None:
    path = Path(__file__).resolve().parents[2] / "configs" / "graph_v1.json"
    graph = load_graph(path)
    assert len(graph.nodes) == 27
    assert len(graph.edges) == 55
    assert graph.n_cases == 36
    nodes = set(graph.nodes)
    assert all(a in nodes and b in nodes for a, b in graph.edges)