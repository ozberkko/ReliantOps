"""Evaluate the official BARO rankings of the validation split with our evaluator.

Reads the RCAEval output of the official run, validation cases only.
Usage:  python scripts/eval_baro_official.py <RCAEval output/results folder>
"""

import json
import sys
from pathlib import Path

from reliantops.evaluation import fault_family
from reliantops.rca_evaluation import (
    ground_truth_service,
    position_of,
    summarize_rankings,
)


def service_ranking(ranks: list) -> list[str]:
    """Metric ranks -> service ranks (RCAEval's conversion and deduplication)."""
    services: list[str] = []
    for item in ranks:
        service = str(item).split("_")[0].replace("-db", "")
        if service not in services:
            services.append(service)
    return services


def show(label: str, m) -> None:
    print(
        f"{label:12s}n={m.n_cases:2d} top1={m.top1:.2f} top3={m.top3:.2f} "
        f"hit5={m.hit5:.2f} avg5={m.avg5:.2f} mrr={m.mrr:.3f}"
    )


def main(results: str) -> None:
    split = json.loads(
        Path("configs/re2tt_split_v1.json").read_text(encoding="utf-8")
    )["split"]
    positions = {}
    for name in split["validation"]:
        path = Path(results) / f"{name.removeprefix('re2tt_')}.json"
        ranks = json.loads(path.read_text(encoding="utf-8"))["0"]
        positions[name] = position_of(service_ranking(ranks),
         ground_truth_service(name))
        print(f"{name:34s} rank={positions[name]}")

    print()
    show("BARO all", summarize_rankings(list(positions.values())))
    for family in sorted({fault_family(n) for n in positions}):
        chosen = [p for n, p in positions.items() if fault_family(n) == family]
        show(f"BARO {family}", summarize_rankings(chosen))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])