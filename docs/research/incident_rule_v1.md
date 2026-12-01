# Incident Rule v1

Written before any incident-level result was computed. Incident grouping
sits downstream of detection and does not change Recall, window-level FPR
or MTTD, which stay defined by `alert_rule_v1.md`.

- Input: alerts, i.e. time steps with step score >= the frozen tau of the
  detector (`configs/baseline_tau_v1.json`, `configs/ml_tau_v2.json`).
- Each alert carries the service, and for column-level detectors the metric
  column, that produced the step score (the arg-max of the detector's
  score). Isolation Forest v2 attributes at service level only (metric is
  none); the deduplication key is then (service, none). Detectors without
  per-service attribution (Isolation Forest v1) are not used for incidents.
- Alert event: one `AnomalyEvent` per alert, severity "alert" (no graded
  severity in v1), observed_value = step score.
- Grouping: alerts of one case whose gap to the previous alert is at most
  60 s (one FPR window) belong to the same incident. The gap value is fixed
  and not tuned. The gap is measured between consecutive alerts, so an incident can be much
  longer than 60 s. The value is a design decision fixed in advance for
  operational use, not the result of an experiment, and it is not tuned.
  Grouping is temporal only: alerts from different services in one incident
  do not imply a common root cause.
- Deduplication inside an incident: alerts with the same (service, metric)
  are merged into one entry with the first time, last time, count and
  maximum score.
- An incident has a start (first alert time), an end (last alert time), the
  set of involved services and the merged entries.
- Invariant: the start of the first incident after injection equals the
  earliest alert after injection, so MTTD is unchanged by grouping.
- Evaluated on the validation split only; the test split stays closed until
  Week 14.
- Raw alert events are kept; an incident refers to them, so the grouped
  view can always be checked against the raw alerts.
- Identifying the root cause is not the task of the incident engine; it
  only groups and summarizes alerts (root-cause ranking is Week 10).
- Service-level attribution is stored as `metric_name = "service-level"`
  (the schema requires a non-empty metric name), so the deduplication key
  of Isolation Forest v2 alerts is (service, "service-level").
- For evaluation, the pre-injection and post-injection windows of a case
  are grouped separately, because the injection time is the evaluation
  boundary; otherwise an incident could span the injection and the
  invariant above would be meaningless. The grouping function itself does
  not know the injection time.
- Attribution names are split at the first "_" and must contain at most one
  (true for all 337 RE2-TT columns, checked on 2026-12-01); a name with more
  than one "_" raises an error instead of being split silently.