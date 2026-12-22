"""Compare the official RE2-TT simple_metrics.csv with our metrics.parquet.

One case, read-only.
Usage:  python scripts/compare_official_metrics.py <official case dir> <our case dir>
"""

import sys
from pathlib import Path

import numpy as np
import pyarrow.csv as pacsv
import pyarrow.parquet as pq


def values(table, name: str) -> np.ndarray:
    return table[name].to_numpy(zero_copy_only=False).astype(float)


def main(official: str, ours: str) -> None:
    a = pacsv.read_csv(Path(official) / "simple_metrics.csv")
    b = pq.read_table(Path(ours) / "metrics.parquet")
    ca, cb = set(a.column_names), set(b.column_names)
    print(
        f"official: rows={a.num_rows} cols={len(ca)} | "
        f"ours: rows={b.num_rows} cols={len(cb)}"
    )
    print(f"shared={len(ca & cb)}")
    print(f"official only ({len(ca - cb)}): {sorted(ca - cb)[:8]}")
    print(f"ours only ({len(cb - ca)}): {sorted(cb - ca)[:8]}")
    if a.num_rows != b.num_rows:
        return
    print("same time axis:", np.array_equal(values(a, "time"), values(b, "time")))
    worst, nan_mismatch = 0.0, 0
    for name in sorted((ca & cb) - {"time"}):
        x, y = values(a, name), values(b, name)
        nan_mismatch += int((np.isnan(x) != np.isnan(y)).sum())
        both = ~(np.isnan(x) | np.isnan(y))
        if both.any():
            worst = max(worst, float(np.abs(x[both] - y[both]).max()))
    print(f"largest absolute difference on shared columns: {worst}")
    print(f"cells that are NaN in only one of the two: {nan_mismatch}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])