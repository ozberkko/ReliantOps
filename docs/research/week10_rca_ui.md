# Week 10: RCA scoring v1 and UI v0

## Built
- Rules fixed before any ranking (`rca_rule_v1.md`, plus an amendment on
  tied ranks in fusion written before any fused result): 68 candidates,
  window [t0, t0 + 720] with the injection time as input (as in RCAEval),
  evidence from the frozen z-score deviation table, ties alphabetical, B0 as
  a closed-form expectation.
- `rca.py` (candidates, service table, ranking, onset, fusion),
  `rca_evaluation.py` (ground truth from the case name, Top-1/3, Hit@5,
  Avg@5, MRR, B0); tests.
- Results documents: `rca_b2_validation_v1.md`, `rca_a1_validation_v1.md`.
- UI v0: `demo_view.py`, `scripts/export_demo.py`, `ui/index.html`, served at
  `/ui`; `ui/data/` holds the generated validation views.

## Validation results (development, 18 cases, 3 distinct target services)
| Method | Top-1 | Top-3 | Hit@5 | Avg@5 | MRR |
|---|---|---|---|---|---|
| B0 (chance) | 0.01 | 0.04 | 0.07 | 0.04 | 0.071 |
| B2 (telemetry) | 0.78 | 0.89 | 0.94 | 0.88 | 0.842 |
| T (temporal alone) | 0.50 | 0.67 | 0.67 | 0.61 | 0.570 |
| A1 (B2 + T) | 0.61 | 0.89 | 0.94 | 0.84 | 0.759 |

- B2 is far above chance. cpu is 3 of 3 at rank 1 although the z-score
  detector missed it in H1: ranking compares services within a window and
  needs no threshold, and the injection time is an input.
- loss is the weak family (ranks 13, 4, 3); socket 2 of 3 at rank 1.
- A1 is below B2: the loss comes from the three `travel delay` cases
  (effectively one observation). The temporal component is uninformative
  where no service reaches tau.
- Nothing was changed in response to these results.

## Limits
- Three target services in validation, three cases per family.
- Ceiling: 14 of 18 cases at rank 1 leave little room for B3; a 10-point
  Top-1 difference is about two cases (input for the Week 13 power analysis).
- Service score = maximum over columns; services with more columns have more
  chances for a high maximum; not corrected.
- Evidence is deviation, not causality. The UI shows ground truth for
  evaluation only.

## Open items
- Week 11: graph component of B3 and the ablations; direction (callers,
  callees, both) and the way distance becomes a score must be written before
  any ranking is computed. B3 uses the same T, so graph evidence must make up
  for the temporal component.
- Graph covers 27 of 68 candidates; the others get a neutral graph
  contribution (rule `rca_rule_v1.md`).
- Rule for atypical cases, still open from Week 7.
- Test split stays closed until Week 14.