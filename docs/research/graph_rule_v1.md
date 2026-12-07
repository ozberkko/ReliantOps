# Graph Rule v1 (service dependency graph)

Written before any graph was built or any RCA result was computed.

- Purpose: a static caller-to-callee graph from traces, used by the
  graph-aware RCA (B3) and its ablations.
- Nodes: the 27 trace services, with raw names (`re2tt_service_names_v1.md`).
  The 41 metric-only services (databases and services without traces) are
  not graph nodes in v1. How B3 treats them is a Week 10 decision.
- Edge A -> B: a span of service B whose parent span is in the same trace
  file and belongs to service A, with A != B. Spans whose parent is not
  present in the file are skipped; the skipped share is reported.
- Edge attributes: total child spans (`calls`) and number of cases that
  support the edge (`cases`).
- Built only from the pre-injection windows [t0 - 720 s, t0) of the
  calibration cases, so no fault effect enters the graph. Validation and
  test traces are not used to build it. Validation pre-windows may be used
  to describe coverage; the test split stays closed.
- An edge is kept if it is supported by at least half of the calibration
  cases. The value is fixed in advance and not tuned.
- Cases with low trace volume or partial parent links are not excluded in
  v1 (no exclusion rule exists; see `re2tt_trace_log_inventory_v1.md`).
  A description with and without them is allowed, as a sensitivity check
  only.
- One fixed graph for all cases (topology is treated as static); it is not
  rebuilt per case.
- The graph is an approximation of call dependencies and not a proof of
  fault propagation.
- Frozen in `configs/graph_v1.json` once built; changes require a new
  versioned file and a recorded reason.