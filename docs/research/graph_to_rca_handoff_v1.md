# Graph to RCA handoff v1

Interface between the service graph (Week 9) and RCA scoring (Weeks 10-11).
No RCA score or ranking has been computed so far.

## What the graph gives RCA

`load_graph("configs/graph_v1.json")`, `callees`, `callers`,
`hop_distance(directed=False|True)` on the 27 trace services (55 edges,
caller to callee). The graph is built from calibration pre-windows only,
so it carries no fault effect and no validation or test information and
can be used for any case without leakage.

## What it does not give

- No proximity score and no choice of direction: whether upstream
  (callers), downstream (callees) or both matter, and how distance becomes
  a score, is a Week 11 decision that has to be fixed before any ranking
  result is computed.
- No view of the 41 metric-only services (databases, services without
  traces); the helpers raise an error for them. Week 10 has to decide how
  B2 (telemetry only, 68 services) and B3 (graph, 27 services) share a
  candidate set.
- Edge weights (`calls`, `cases`) exist but are not used by the helpers.

## Limits

Observed call relations only, not fault propagation; static topology,
checked on 17 validation cases (`graph_v1_notes.md`); low-volume cases are
not represented in the validation check.