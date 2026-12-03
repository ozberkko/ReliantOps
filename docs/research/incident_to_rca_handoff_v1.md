# Incident to RCA handoff v1

Interface between the incident engine (Week 8) and RCA scoring (Week 10).
No RCA score or ranking has been computed so far.

## What an incident gives RCA

`service_evidence(incident)`: for each service that produced an alert in
the incident, ordered by first alert time: first time, last time, alert
count, maximum step score and the metrics that alerted.

## What it does not give

- No ground truth: injection time and target service are not part of the
  interface.
- No verdict: onset order is temporal order, not causality.
- Alerts carry only the arg-max attribution of each time step. A service
  appears only if it had the highest score at some alert step; services
  with weaker deviations are not visible. For Isolation Forest v2 the
  attribution is at service level.
- Only time steps with score >= tau create alerts, so deviations below the
  frozen thresholds are invisible to RCA.

## Open question for Week 10

B2/B3 use telemetry at service level. The arg-max view above may be too
sparse for them; the detectors can expose the full (service, time) score
table (`_deviation`, `_service_scores`). Whether RCA uses that table is a
Week 10 design decision and has to be fixed before any ranking result is
computed, together with the ground-truth service mapping
(`service-identity-mapping-v0.md`).