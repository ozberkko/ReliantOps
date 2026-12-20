"""B2, A0, A1, A2 and B3 on the validation split.

Rule: docs/research/rca_rule_v1_graph.md. The test split is never loaded.

Usage:  python scripts/run_rca_methods.py <data folder>
"""

import json
import sys
from pathlib import Path

import numpy as np
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.evaluation import fault_family
from reliantops.graph import load_graph
from reliantops.rca import METHODS, candidate_services, rank_methods, service_table
from reliantops.rca_evaluation import (
    b0_expected,
    ground_truth_service,
    position_of,
    summarize_rankings,
)
from reliantops.series import load_metric_series


def show(label: str, m) -> None:
    cases = f"n={m.n_cases:2d} " if m.n_cases else "n=-- "
    print(
        f"{label:11s}{cases}top1={m.top1:.2f} top3={m.top3:.2f} "
        f"hit5={m.hit5:.2f} avg5={m.avg5:.2f} mrr={m.mrr:.3f}"
    )


def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(root: str) -> None:
    features = read_json("configs/re2tt_features_v1.json")["columns"]
    split = read_json("configs/re2tt_split_v1.json")["split"]
    tau = read_json("configs/baseline_tau_v1.json")["tau"]["zscore"]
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
    print(f"candidates={len(candidates)} validation cases={len(validation)}")

    positions: dict[str, dict] = {method: {} for method in METHODS}
    for name, s in validation.items():
        truth = ground_truth_service(name)
        table = service_table(detector, s.values[s.post], candidates)
        rankings = rank_methods(table, candidates, tau, graph)
        for method, ranking in rankings.items():
            positions[method][name] = position_of(ranking, truth)
        row = " ".join(f"{m}={positions[m][name]!s:>3}" for m in METHODS)
        print(f"{name:34s} {row}")

    print()
    show("B0", b0_expected(len(candidates)))
    for method in METHODS:
        show(f"{method} all", summarize_rankings(list(positions[method].values())))
    for family in sorted({fault_family(n) for n in validation}):
        for method in METHODS:
            chosen = [
                p for n, p in positions[method].items() if fault_family(n) == family
            ]
            show(f"{method} {family}", summarize_rankings(chosen))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])