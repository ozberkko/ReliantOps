"""Compare service names across metrics, traces and logs (names only).

Usage:  python scripts/compare_service_names.py <data folder> <case> [<case> ...]
"""

import json
import sys
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq


def names(path: Path, column: str) -> set[str]:
    if not path.is_file():
        return set()
    table = pq.read_table(path, columns=[column])
    return {v for v in pc.unique(table[column]).to_pylist() if v is not None}


def main(root: str, cases: list[str]) -> None:
    features = json.loads(
        Path("configs/re2tt_features_v1.json").read_text(encoding="utf-8")
    )["columns"]
    metric = {c.split("_", 1)[0] for c in features}
    trace: set[str] = set()
    log: set[str] = set()
    for case in cases:
        folder = Path(root) / case
        trace |= names(folder / "traces.parquet", "serviceName")
        log |= names(folder / "logs.parquet", "container_name")

    print(
        f"metric prefixes={len(metric)} trace services={len(trace)} "
        f"log containers={len(log)}"
    )
    print(f"trace & metric: {len(trace & metric)}")
    print(f"trace only: {sorted(trace - metric)}")
    print(f"metric only ({len(metric - trace)}): {sorted(metric - trace)}")
    print(f"log & trace: {len(log & trace)}; log & metric: {len(log & metric)}")
    print(f"log only: {sorted(log - metric - trace)}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2:])