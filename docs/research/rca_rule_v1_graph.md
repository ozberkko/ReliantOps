# RCA Rule v1, graph component and ablations (Week 11)

Written before any graph-based ranking was computed. It extends
`rca_rule_v1.md`; nothing there is changed.

- Graph: `configs/graph_v1.json` (27 trace services). Caller-to-callee edges
  are followed in both directions, because a fault can show up in callers
  (slow callee) and in callees (load). Directed variants may be reported as
  a sensitivity check only and are not used to choose a method.
- Seed set A: the five services with the highest B2 score of the case (ties
  alphabetical, as in the final ranking). The value 5 equals the Hit@5
  metric and is not tuned.
- Graph component G: for a candidate s in the graph,
  G(s) = sum over u in A, u != s, u in the graph and reachable from s, of
  1 / hops(s, u). Candidates outside the graph and graph services with no
  reachable member of A get G = 0. No weight or decay parameter.
- Methods, all on the 68 candidates with the window and evidence of
  `rca_rule_v1.md`:
  - B2: telemetry only.
  - A0: B2 with the services outside the graph placed after all graph
    services (control for restricting the candidates to the graph).
  - A1: reciprocal rank fusion of B2 and T.
  - A2: reciprocal rank fusion of B2 and G.
  - B3: reciprocal rank fusion of B2, T and G (k = 60, tied services share a
    rank).
- The protocol comparison is B3 versus B2. A0 and A2 are diagnostics that
  separate the effect of the 27-service restriction from the effect of graph
  structure; no method is selected from them.
- Ground truth, window, ties, metrics and the evaluated cases are as in
  `rca_rule_v1.md`: validation split only, test closed until Week 14.
- No parameter is tuned. Any change after results are seen is a labelled
  post-hoc variant, run once and reported next to the v1 result.
- Limits: G rewards services close to anomalous services, which is not
  causality; services at the centre of an anomalous cluster may outrank the
  true source; the graph has trace services only; B3 includes T, which was
  uninformative or harmful in A1 on validation.