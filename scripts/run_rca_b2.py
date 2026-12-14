"""B2 (telemetry-only RCA) and the B0 chance reference on validation.

Rule: docs/research/rca_rule_v1.md. The test split is never loaded.

Usage:  python scripts/run_rca_b2.py <data folder>
"""

import json
import sys
from pathlib import Path

import numpy as np
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.evaluation import fault_family
from reliantops.rca import candidate_services, rank_candidates, service_table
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
        f"{label:10s}{cases}top1={m.top1:.2f} top3={m.top3:.2f} "
        f"hit5={m.hit5:.2f} avg5={m.avg5:.2f} mrr={m.mrr:.3f}"
    )


def main(root: str) -> None:
    features = json.loads(
        Path("configs/re2tt_features_v1.json").read_text(encoding="utf-8")
    )["columns"]
    split = json.loads(
        Path("configs/re2tt_split_v1.json").read_text(encoding="utf-8")
    )["split"]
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

    positions: dict[str, int | None] = {}
    for name, s in validation.items():
        truth = ground_truth_service(name)
        if truth not in candidates:
            raise ValueError(f"{name}: ground truth {truth} is not a candidate")
        table = service_table(detector, s.values[s.post], candidates)
        ranking = rank_candidates(table.max(axis=0), candidates)
        positions[name] = position_of(ranking, truth)
        print(f"{name:34s} rank={positions[name]:>2} top3={ranking[:3]}")

    print()
    show("B0", b0_expected(len(candidates)))
    show("B2 all", summarize_rankings(list(positions.values())))
    families = sorted({fault_family(n) for n in positions})
    for family in families:
        chosen = [p for n, p in positions.items() if fault_family(n) == family]
        show(f"B2 {family}", summarize_rankings(chosen))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])