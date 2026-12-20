# Week 11: graph-aware RCA and ablations

## Built
- Rules fixed before any graph-based ranking (`rca_rule_v1_graph.md`): graph
  component G (inverse hop distance to the five most anomalous services,
  edges in both directions, no tuned parameter), ablations A0, A1, A2 and the
  protocol method B3 (reciprocal rank fusion of B2, T and G).
- `rca.py`: `seed_services`, `graph_scores`, `rank_methods`; tests.
- `scripts/run_rca_methods.py`, `scripts/diagnose_graph.py`,
  `scripts/diagnose_edges.py`.
- Results and diagnosis: `rca_methods_validation_v1.md`,
  `rca_graph_diagnosis_v1.md`, `graph_auth_isolation_v1.md`.
- RCA v1 frozen in `configs/rca_v1.json` with a test that checks it against
  the code.

## Validation results (development, 18 cases, 3 distinct target services)
| Method | Top-1 | Top-3 | Hit@5 | Avg@5 | MRR |
|---|---|---|---|---|---|
| B0 (chance) | 0.01 | 0.04 | 0.07 | 0.04 | 0.071 |
| B2 (telemetry) | 0.78 | 0.89 | 0.94 | 0.88 | 0.842 |
| A0 (B2, graph services only) | 0.78 | 0.89 | 1.00 | 0.90 | 0.852 |
| A1 (B2 + T) | 0.61 | 0.89 | 0.94 | 0.84 | 0.759 |
| A2 (B2 + G) | 0.39 | 0.56 | 0.89 | 0.60 | 0.547 |
| B3 (B2 + T + G) | 0.39 | 0.72 | 0.94 | 0.68 | 0.573 |

## Findings
- The H2 expectation (B3 above B2) is not supported on validation; the drop
  comes from the graph component (A2 is close to B3).
- G behaves like a centrality score: services at the top of G have a median
  degree of 8 (graph median 3) and recur across cases with different targets.
  It helps where the target is a hub surrounded by anomalous services (loss).
- `ts-auth-service` is the only isolated node: its calls are not visible
  between traced services (entry point, database recorded as its own spans),
  so G displaces it in all six auth validation cases.
- Restricting the candidates to the graph services (A0) slightly improves
  B2 (Hit@5 1.00, MRR 0.852).

## Decision
No post-hoc variant of G is run: with three target services in validation a
new formula would be fitted to them, and the causes found are structural.
RCA v1 is frozen with B3 as defined. Graph v1 is not changed.

## Limits
- Three target services and three cases per family in validation.
- The graph is built from traces only and is not a model of fault propagation.
- Conclusions are limited to RE2-TT validation.

## Open items
- Week 12 (buffer): UI method comparison; rule for atypical cases (open since
  Week 7); anything that slipped.
- Week 13: external baseline reproduction gate (BARO), power analysis (B2
  ceiling and seed noise are inputs), lab run matrix; chance level and the
  ranking evaluator already exist.
- Test split stays closed until Week 14.