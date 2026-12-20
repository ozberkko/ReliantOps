"""Read-only error analysis of the graph component G on validation.

Changes no rule, threshold or result. The test split is never loaded.

Usage:  python scripts/diagnose_graph.py <data folder>
"""

import json
import statistics
import sys
from pathlib import Path

import numpy as np
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.graph import callees, callers, load_graph
from reliantops.rca import (
    candidate_services,
    competition_ranks,
    graph_scores,
    seed_services,
    service_table,
)
from reliantops.rca_evaluation import ground_truth_service
from reliantops.series import load_metric_series


def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(root: str) -> None:
    features = read_json("configs/re2tt_features_v1.json")["columns"]
    split = read_json("configs/re2tt_split_v1.json")["split"]
    graph = load_graph("configs/graph_v1.json")
    base = Path(root)

    def load(names: list[str]) -> dict:
        return {n: load_metric_series(base / n, features) for n in names}

    calibration = load(split["calibration"])
    validation = load(split["validation"])
    reference = np.vstack([s.values[s.pre] for s in calibration.values()])
    detector = ZScoreDetector(features)
    detector.fit(reference)
    candidates = candidate_services(features)

    def degree(service: str) -> int:
        return len(set(callers(graph, service)) | set(callees(graph, service)))

    in_seeds, g_ranks, truth_deg, top_deg = [], [], [], []
    for name, s in validation.items():
        truth = ground_truth_service(name)
        table = service_table(detector, s.values[s.post], candidates)
        b2 = table.max(axis=0)
        seeds = seed_services(b2, candidates)
        g = graph_scores(graph, candidates, seeds)
        ranks = competition_ranks(g)
        position = candidates.index(truth)
        top = np.argsort(-g, kind="stable")[:3]
        best = candidates[top[0]]

        in_seeds.append(truth in seeds)
        g_ranks.append(int(ranks[position]))
        truth_deg.append(degree(truth))
        top_deg.append(degree(best))
        shown = ", ".join(f"{candidates[i]}={g[i]:.2f}" for i in top)
        print(
            f"{name:34s} truth_in_seeds={str(truth in seeds):5s} "
            f"G(truth)={g[position]:.2f} G_rank={ranks[position]:>2} "
            f"deg(truth)={degree(truth):>2} | top G: {shown}"
        )

    print()
    print(f"truth in seeds: {sum(in_seeds)} of {len(in_seeds)}")
    print(f"truth rank by G alone: median={statistics.median(g_ranks)} "
          f"first={sum(r == 1 for r in g_ranks)}")
    print(f"degree: truth median={statistics.median(truth_deg)}, "
          f"top-G service median={statistics.median(top_deg)}, "
          f"graph median={statistics.median(degree(n) for n in graph.nodes)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])