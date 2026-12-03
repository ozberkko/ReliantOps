# Incident engine v1 on the validation split

Development result, 18 validation cases; the test split is not loaded.
Rule: `incident_rule_v1.md`, written before this result. Pre- and
post-injection windows are grouped separately.

## Output (`scripts/run_incidents.py`)

```
[zscore] tau=17.9714
    pre : alerts=382 incidents=6
    post: alerts=8020 incidents=14
    alerts per incident: 420.1
    incident duration s: median=672.0 max=717.0
    services per incident: median=2.0 max=12
    invariant violations: 0 of 18 cases
[ewma] tau=52.7565
    pre : alerts=396 incidents=6
    post: alerts=7998 incidents=14
    alerts per incident: 419.7
    incident duration s: median=668.0 max=717.0
    services per incident: median=1.5 max=11
    invariant violations: 0 of 18 cases
[iforest_v2] tau=4.9069
    pre : alerts=353 incidents=6
    post: alerts=7970 incidents=23
    alerts per incident: 287.0
    incident duration s: median=134.0 max=707.0
    services per incident: median=1 max=6
    invariant violations: 0 of 18 cases
```

## Notes

- Invariants hold: 0 violations in 18 cases for all three detectors (every
  raw alert is in exactly one incident; the start of the first post incident
  equals the MTTD of `evaluate_case`).
- Observation: for z-score and EWMA, 14 post incidents equal the 14 detected
  cases, so each detected case yields one incident; with a 60 s chained gap
  the incident spans almost the whole post window (median 668 to 672 s of
  721 s). Isolation Forest v2 is more fragmented (23 incidents for 15 detected
  cases, median 134 s).
- With this gap, grouping alone does not separate sub-events; the
  information is in the merged entries (service, metric, first time, count,
  maximum score). Use of the entries for temporal RCA scoring is a Week 10
  question.
- No gap, ordering or deduplication change is made in response.