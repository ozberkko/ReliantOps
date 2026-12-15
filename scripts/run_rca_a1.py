"""B2, temporal component T and ablation A1 (fusion) on validation.

Rule: docs/research/rca_rule_v1.md. The test split is never loaded.

Usage:  python scripts/run_rca_a1.py <data folder>
"""

import json
import sys
from pathlib import Path

import numpy as np
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.evaluation import fault_family
from reliantops.rca import (
    candidate_services,
    fuse_scores,
    onset_scores,
    rank_candidates,
    service_table,
)
from reliantops.rca_evaluation import (
    b0_expected,
    ground_truth_service,
    position_of,
    summarize_rankings,
)
from reliantops.series import load_metric_series

METHODS = ("B2", "T", "A1")


def show(label: str, m) -> None:
    cases = f"n={m.n_cases:2d} " if m.n_cases else "n=-- "
    print(
        f"{label:11s}{cases}top1={m.top1:.2f} top3={m.top3:.2f} "
        f"hit5={m.hit5:.2f} avg5={m.avg5:.2f} mrr={m.mrr:.3f}"
    )


def main(root: str) -> None:
    features = json.loads(
        Path("configs/re2tt_features_v1.json").read_text(encoding="utf-8")
    )["columns"]
    split = json.loads(
        Path("configs/re2tt_split_v1.json").read_text(encoding="utf-8")
    )["split"]
    tau = json.loads(
        Path("configs/baseline_tau_v1.json").read_text(encoding="utf-8")
    )["tau"]["zscore"]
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
        b2 = table.max(axis=0)
        onset = onset_scores(table, tau)
        scores = {"B2": b2, "T": onset, "A1": fuse_scores([b2, onset])}
        for method, values in scores.items():
            ranking = rank_candidates(values, candidates)
            positions[method][name] = position_of(ranking, truth)
        row = " ".join(f"{m}={positions[m][name]!s:>3}" for m in METHODS)
        print(f"{name:34s} {row} onset_services={int(np.isfinite(onset).sum())}")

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