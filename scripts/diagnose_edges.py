"""Read-only look at why a service has no cross-service edge (structure only).

Usage:  python scripts/diagnose_edges.py <data folder> <case> <service> [...]
"""

import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

COLUMNS = [
    "traceID", "spanID", "parentSpanID", "serviceName", "operationName",
    "startTimeMillis",
]


def top(table: pa.Table, column: str, n: int = 5) -> list:
    counted = table.group_by(column).aggregate([([], "count_all")])
    return counted.sort_by([("count_all", "descending")]).slice(0, n).to_pylist()


def main(root: str, case: str, services: list[str]) -> None:
    folder = Path(root) / case
    t0 = int((folder / "inject_time.txt").read_text(encoding="utf-8").strip())
    table = pq.read_table(folder / "traces.parquet", columns=COLUMNS)
    seconds = table["startTimeMillis"].to_numpy() // 1000
    window = table.filter(pa.array((seconds >= t0 - 720) & (seconds < t0)))
    parents = table.select(["traceID", "spanID", "serviceName"]).rename_columns(
        ["traceID", "spanID", "parent_service"]
    )
    print(f"case={case} pre-window spans={window.num_rows}")

    for service in services:
        own = window.filter(pc.equal(window["serviceName"], service))
        with_parent = own.filter(pc.is_valid(own["parentSpanID"]))
        found = with_parent.join(
            parents,
            keys=["traceID", "parentSpanID"],
            right_keys=["traceID", "spanID"],
            join_type="inner",
        )
        print(f"[{service}] spans={own.num_rows}")
        print(
            f"    no parent id={own.num_rows - with_parent.num_rows} "
            f"parent id present={with_parent.num_rows} "
            f"parent found in file={found.num_rows}"
        )
        print("    parent services:", top(found, "parent_service"))
        print("    operations:", top(own, "operationName"))

        mine = table.filter(pc.equal(table["serviceName"], service))
        mine = mine.select(["traceID", "spanID"])
        kids = window.select(["traceID", "parentSpanID", "serviceName"]).join(
            mine,
            keys=["traceID", "parentSpanID"],
            right_keys=["traceID", "spanID"],
            join_type="inner",
        )
        print("    child services:", top(kids, "serviceName"))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])