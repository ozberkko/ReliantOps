# Week 8: incident engine v1

## Built
- Rules fixed before any result (`incident_rule_v1.md`): temporal grouping
  with a 60 s gap between consecutive alerts (chained), deduplication on
  (service, metric), raw alerts kept, pre- and post-injection windows
  grouped separately, no root-cause claim.
- Attribution (`attribute`) for z-score, EWMA (column) and the per-service
  Isolation Forest v2 (service). Scores and frozen thresholds unchanged;
  the validation results were re-run and did not move.
- `alerts.py`: alerts as canonical `AnomalyEvent`s (deterministic ids,
  UTC time, severity "alert"); attribution names with more than one "_"
  raise an error (all 337 RE2-TT columns have exactly one).
- `incidents.py`: `group_alerts`, `service_evidence` (per-service view
  ordered by first alert).
- `scripts/run_incidents.py`; tests for alerts, grouping, deduplication
  and the evidence view.

## Validation results (development, 18 cases; test split not loaded)
Output and notes: `incident_validation_v1.md`.

| Detector | Post alerts / incidents | Pre alerts / incidents | Post incident duration (median) |
|---|---|---|---|
| z-score | 8020 / 14 | 382 / 6 | 672 s |
| EWMA | 7998 / 14 | 396 / 6 | 668 s |
| Isolation Forest v2 | 7970 / 23 | 353 / 6 | 134 s |

- Invariants hold: 0 violations in 18 cases for every detector (every raw
  alert in exactly one incident; first post incident start equals MTTD).
- For z-score and EWMA the 14 post incidents match the 14 detected cases,
  so each detected case yields one incident that spans almost the whole
  post window. Isolation Forest v2 is more fragmented.
- Pre-window incidents are grouped false alarms. They are not an FPR;
  window-level FPR stays defined by `alert_rule_v1.md`.

## Interpretation (not verified)
With a chained 60 s gap the grouping alone does not separate sub-events;
the information sits in the merged entries (service, metric, first time,
count, maximum score). Whether this suffices for RCA is a Week 10 question.

## Limits
- Attribution is the arg-max of each alert step; weaker deviations are
  invisible. It is not a root-cause statement.
- Onset order is temporal order, not causality.
- The 60 s gap is a design decision fixed in advance and was not tuned.

## Open items
- Metric columns carry 68 service prefixes while traces show 27 services;
  the mapping between the two naming schemes is needed for the service
  graph and RCA (`service-identity-mapping-v0.md`).
- Rule for atypical cases from the inventory (low volume, partial parent
  links, truncated windows, `train-service_socket_1`): to be written before
  results are used and applied to all cases.
- Week 9: build graphs per case or pooled, and whether test-split traces
  may be used.
- Week 10: whether RCA uses the arg-max evidence or the full
  (service, time) score table; to be fixed before any ranking is computed.
- Test split stays closed until Week 14.