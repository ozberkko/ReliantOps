# Week 9: service dependency graph v1

## Built
- Service names compared across metrics, traces and logs on all 90 cases
  (`re2tt_service_names_v1.md`; names only, no metric values or results).
- Rules fixed before any graph was built (`graph_rule_v1.md`): caller-to-callee
  edges from the pre-injection windows of the calibration cases, edge kept if
  supported by at least half of the cases, one fixed graph for all cases, no
  validation or test traces in the build.
- `graph.py`: `case_edges`, `build_graph`, `load_graph`, `callees`, `callers`,
  `hop_distance`; tests, including one that checks the frozen file.
- `scripts/build_graph.py`; graph frozen in `configs/graph_v1.json`.
- Notes: `graph_v1_notes.md`; interface to RCA: `graph_to_rca_handoff_v1.md`.

## Results (descriptive)
- Names: 68 metric prefixes, 27 trace services, 51 log container names.
  Every trace service and every log container name equals a metric prefix
  (mapping status "exact name match", no canonical id assigned). 41 services
  appear in metrics only (databases and services without traces).
- Graph: 27 nodes, 55 edges, built from 36 calibration cases; the support
  threshold removed no edge; 20 edges appear in every case.
- Validation: for 17 of 18 cases every edge of the case is in the graph and
  every graph edge appears in the case. `re2tt_ts-train-service_socket_1`
  has no cross-service edge in its pre-window (62 spans).

## Limits
- None of the 12 low-volume cases from the inventory is in the validation
  split; the coverage result says nothing about them.
- The graph has trace services only; databases and services without traces
  are not nodes.
- Edges are observed call relations, not proof of fault propagation.
- Static topology was checked on validation cases only; the test split was
  not used.
- Blueprint item "SS graph assumption": not applicable, the scope is RE2-TT
  only (v1.1 supplement, Section 4.2).

## Open items
- Week 10: B2 (telemetry only, 68 services) and B3 (graph, 27 services) need
  a shared candidate set; to be fixed before any ranking is computed.
- Week 11: whether callers, callees or both matter and how distance becomes a
  score; to be fixed before any ranking result.
- Rule for atypical cases (low volume, partial traces, nearly empty
  pre-windows), still open from Week 7.
- Test split stays closed until Week 14.