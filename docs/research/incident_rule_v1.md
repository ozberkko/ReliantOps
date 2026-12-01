# Incident Rule v1

Written before any incident-level result was computed. Incident grouping
sits downstream of detection and does not change Recall, window-level FPR
or MTTD, which stay defined by `alert_rule_v1.md`.

- Input: alerts, i.e. time steps with step score >= the frozen tau of the
  detector (`configs/baseline_tau_v1.json`, `configs/ml_tau_v2.json`).
- Each alert carries the service and metric column that produced the step
  score (the arg-max of the detector's score). Detectors without per-service
  attribution (Isolation Forest v1) are not used for incidents.
- Alert event: one `AnomalyEvent` per alert, severity "alert" (no graded
  severity in v1), observed_value = step score.
- Grouping: alerts of one case whose gap to the previous alert is at most
  60 s (one FPR window) belong to the same incident. The gap value is fixed
  and not tuned.
- Deduplication inside an incident: alerts with the same (service, metric)
  are merged into one entry with the first time, last time, count and
  maximum score.
- An incident has a start (first alert time), an end (last alert time), the
  set of involved services and the merged entries.
- Invariant: the start of the first incident after injection equals the
  earliest alert after injection, so MTTD is unchanged by grouping.
- Evaluated on the validation split only; the test split stays closed until
  Week 14.