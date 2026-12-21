"""Flag structurally atypical RE2-TT cases (flag only, no exclusion).

Reads the structural inventory; no metric values or results.

Usage:  python scripts/flag_atypical.py
"""

import csv
import json
from collections import Counter
from pathlib import Path

from reliantops.atypical import (
    MIN_PARENT_RESOLVED,
    MIN_SERVICES,
    MIN_SPANS,
    WINDOW_EDGE,
    flag_reasons,
)

INVENTORY = Path("docs/research/re2tt_trace_log_inventory_v1.csv")
SPLIT = Path("configs/re2tt_split_v1.json")
OUTPUT = Path("configs/re2tt_atypical_v1.json")


def main() -> None:
    with INVENTORY.open(encoding="utf-8", newline="") as handle:
        flags = {r["case"]: flag_reasons(r) for r in csv.DictReader(handle)}
    split = json.loads(SPLIT.read_text(encoding="utf-8"))["split"]

    by_split = {}
    for name, cases in split.items():
        flagged = [c for c in cases if flags[c]]
        by_split[name] = {"cases": len(cases), "flagged": len(flagged)}
        print(f"{name}: {len(flagged)} of {len(cases)} flagged")
    reasons = Counter(r for values in flags.values() for r in values)
    print(dict(reasons))

    payload = {
        "rule": "docs/research/atypical_case_rule_v1.md",
        "criteria": {
            "min_trace_services": MIN_SERVICES,
            "min_parent_resolved": MIN_PARENT_RESOLVED,
            "min_spans_per_window": MIN_SPANS,
            "window_edge_seconds": WINDOW_EDGE,
        },
        "excluded": [],
        "by_split": by_split,
        "flags": {case: reasons for case, reasons in sorted(flags.items())},
    }
    OUTPUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    main()