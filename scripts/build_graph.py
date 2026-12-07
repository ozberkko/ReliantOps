"""Build the static service call graph from calibration pre-windows.

Rule: docs/research/graph_rule_v1.md. Validation pre-windows are used only
to describe coverage; the test split is never loaded.

Usage:  python scripts/build_graph.py <data folder>
"""

import json
import statistics
import sys
from pathlib import Path

import pyarrow.parquet as pq
from reliantops.graph import MIN_SUPPORT, build_graph, case_edges

COLUMNS = ["traceID", "spanID", "parentSpanID", "serviceName", "startTimeMillis"]
OUTPUT = Path("configs/graph_v1.json")


def edges_of(base: Path, name: str):
    folder = base / name
    t0 = int((folder / "inject_time.txt").read_text(encoding="utf-8").strip())
    table = pq.read_table(folder / "traces.parquet", columns=COLUMNS)
    return case_edges(table, t0)


def spread(values: list[float]) -> str:
    return (
        f"min={min(values):.3f} median={statistics.median(values):.3f} "
        f"max={max(values):.3f}"
    )


def main(root: str) -> None:
    split = json.loads(
        Path("configs/re2tt_split_v1.json").read_text(encoding="utf-8")
    )["split"]
    base = Path(root)

    calibration = []
    for index, name in enumerate(split["calibration"], start=1):
        calibration.append(edges_of(base, name))
        if index % 10 == 0:
            print(f"{index}/{len(split['calibration'])} calibration cases")
    graph = build_graph(calibration)

    observed = set().union(*(case.edges for case in calibration))
    in_all = [e for e, s in graph.edges.items() if s.cases == graph.n_cases]
    resolved = [c.resolved / c.children for c in calibration if c.children]
    print(f"calibration cases={graph.n_cases} nodes={len(graph.nodes)}")
    print(
        f"edges observed in any case={len(observed)} "
        f"kept (>= {MIN_SUPPORT} of cases)={len(graph.edges)} "
        f"in every case={len(in_all)}"
    )
    print(f"parent resolved share per case: {spread(resolved)}")

    kept = set(graph.edges)
    covered, complete, empty = [], [], []
    for name in split["validation"]:
        edges = set(edges_of(base, name).edges)
        if not edges:
            empty.append(name)
            continue
        covered.append(len(edges & kept) / len(edges))
        complete.append(len(edges & kept) / len(kept))
    print(f"validation cases with no edge in the pre-window: {empty}")
    if covered:
        print(f"validation: share of a case's edges in the graph: {spread(covered)}")
        print(f"validation: share of graph edges seen in a case: {spread(complete)}")

    payload = {
        "rule": "docs/research/graph_rule_v1.md",
        "split": "configs/re2tt_split_v1.json",
        "built_from": "pre-injection windows of the calibration cases",
        "min_support": MIN_SUPPORT,
        "n_cases": graph.n_cases,
        "nodes": list(graph.nodes),
        "edges": [
            {"caller": a, "callee": b, "calls": s.calls, "cases": s.cases}
            for (a, b), s in graph.edges.items()
        ],
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])