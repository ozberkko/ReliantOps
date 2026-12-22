"""List official RE2-TT cases whose log or trace time series is empty before injection.

Read-only.
Usage:  python scripts/find_empty_pre_series.py <RCAEval data folder>
"""

import sys
from pathlib import Path

import pyarrow.csv as pacsv

SERIES = ("logts.csv", "tracets_err.csv", "tracets_lat.csv")


def main(root: str) -> None:
    cases = sorted(Path(root, "RE2", "RE2-TT").glob("*/*"))
    bad = 0
    for case in cases:
        t0 = int(float((case / "inject_time.txt").read_text().strip()))
        for name in SERIES:
            path = case / name
            if not path.is_file():
                print(f"{case.parent.name}/{case.name}: {name} missing")
                bad += 1
                continue
            times = pacsv.read_csv(path)["time"].to_numpy()
            pre, post = int((times < t0).sum()), int((times >= t0).sum())
            if pre == 0 or post == 0:
                print(f"{case.parent.name}/{case.name}: {name} pre={pre} post={post}")
                bad += 1
    print(f"cases={len(cases)} problems={bad}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])