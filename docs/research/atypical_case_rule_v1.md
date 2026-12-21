# Atypical Case Rule v1 (flag only, no exclusion)

Written before any test-split result exists. Criteria use only the
structural trace and log inventory (`re2tt_trace_log_inventory_v1.csv`);
no metric value or result enters. The thresholds were chosen after looking
at the inventory of all 90 cases (structure only) and are fixed.

- A case is flagged if any of these holds: fewer than 27 trace services;
  share of spans with a present parent below 0.99; fewer than 100,000 spans
  in the pre or the post window; trace window starts after -700 s or ends
  before +700 s; no log file; log window starts after -700 s or ends
  before +700 s.
- No case is excluded (Protocol Section 3.3: exclusions only on predefined
  technical criteria; a failed detection or ranking is never a reason).
  Exclusions recorded: none.
- Reporting: every primary result uses all cases of its split. For each
  primary result a sensitivity result without flagged cases may be added,
  labelled as such, with the number of cases left.
- Existing validation results are not recomputed or replaced.
- Flags and reasons: `configs/re2tt_atypical_v1.json`, produced by
  `scripts/flag_atypical.py`.

## Result (`scripts/flag_atypical.py`)

```
calibration: 6 of 36 flagged
validation: 2 of 18 flagged
test: 13 of 36 flagged
{'no_logs': 1, 'partial_parent_links': 7, 'trace_window_truncated': 2, 'log_window_truncated': 2, 'few_trace_services': 12, 'low_trace_volume': 13}
```

- 21 of 90 cases are flagged; none is excluded.
- The flagged cases are unevenly spread: 2 of 18 in validation, 13 of 36 in
  the test split. Validation results therefore describe mostly typical
  cases; the sensitivity analysis matters more for the test split.