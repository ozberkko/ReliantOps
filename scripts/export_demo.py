"""Export UI data for the validation split (read-only on the data).

Writes ui/data/index.json and one JSON file per validation case. The test
split is never loaded.

Usage:  python scripts/export_demo.py <data folder>
"""

import json
import sys
from pathlib import Path

import numpy as np
from reliantops.demo_view import case_view
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.rca import candidate_services
from reliantops.series import load_metric_series

OUTPUT = Path("ui/data")


def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(root: str) -> None:
    features = read_json("configs/re2tt_features_v1.json")["columns"]
    split = read_json("configs/re2tt_split_v1.json")["split"]
    tau = read_json("configs/baseline_tau_v1.json")["tau"]["zscore"]
    base = Path(root)

    reference = np.vstack(
        [
            (s := load_metric_series(base / n, features)).values[s.pre]
            for n in split["calibration"]
        ]
    )
    detector = ZScoreDetector(features)
    detector.fit(reference)
    candidates = candidate_services(features)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    index = []
    for name in split["validation"]:
        series = load_metric_series(base / name, features)
        view = case_view(name, series, detector, candidates, tau)
        (OUTPUT / f"{name}.json").write_text(
            json.dumps(view, indent=1) + "\n", encoding="utf-8"
        )
        index.append(
            {
                "case": name,
                "family": view["family"],
                "ground_truth": view["ground_truth"],
                "truth_rank": view["truth_rank"],
            }
        )
        print(f"{name}: truth_rank={view['truth_rank']}")

    (OUTPUT / "index.json").write_text(
        json.dumps({"cases": index}, indent=1) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(index)} cases to {OUTPUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])