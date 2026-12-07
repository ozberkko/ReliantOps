# Graph v1 notes

Static caller-to-callee service graph, frozen in `configs/graph_v1.json`.
Rule: `graph_rule_v1.md`, written before the graph was built. Built from the
pre-injection windows of the 36 calibration cases by
`scripts/build_graph.py`. Validation pre-windows were used to describe
coverage only; the test split was not loaded.

## Output (`scripts/build_graph.py`)

```
<10/36 calibration cases
20/36 calibration cases
30/36 calibration cases
calibration cases=36 nodes=27
edges observed in any case=55 kept (>= 0.5 of cases)=55 in every case=20
parent resolved share per case: min=0.425 median=1.000 max=1.000
validation cases with no edge in the pre-window: ['re2tt_ts-train-service_socket_1']
validation: share of a case's edges in the graph: min=1.000 median=1.000 max=1.000
validation: share of graph edges seen in a case: min=1.000 median=1.000 max=1.000>
```

## Edge support (edges per number of supporting calibration cases)

```
[(32, 35), (36, 20)]
```

## Observations

- 27 nodes and 55 edges; the support threshold (half of the cases) removed
  no edge. 55 matches the per-case maximum seen in the trace inventory.
- 20 edges appear in every calibration case; the other edges are missing
  in some cases (the low-volume cases show about 20 services in the
  inventory).
- Share of spans with a resolved parent per calibration case: median 1.0,
  minimum 0.425.
- Validation: for 17 of 18 cases every edge of the case is in the graph and
  every graph edge appears in the case (shares 1.000).
- `re2tt_ts-train-service_socket_1` has no cross-service edge in its
  pre-window (62 spans; see the inventory).

## Limits

- None of the 12 low-volume cases from the inventory is in the validation
  split, so the coverage result says nothing about low-volume cases.
- The graph has the 27 trace services only. The 41 metric-only services
  (databases, services without traces) are not nodes.
- Edges are observed call relations, not proof of fault propagation.
- One fixed graph for all cases; the static-topology assumption holds for
  the 17 validation cases above and is not tested for the test split.

## Not changed in response

The support threshold, window and node set are unchanged. Any change needs
a new versioned file and a recorded reason.