# Graph component diagnosis (validation, read-only)

Script `scripts/diagnose_graph.py`. No rule, threshold or result changed.

## Output

```
re2tt_ts-auth-service_disk_1       truth_in_seeds=True  G(truth)=0.00 G_rank=25 deg(truth)= 0 | top G: ts-food-service=1.50, ts-travel-service=1.50, ts-travel2-service=1.33
re2tt_ts-auth-service_disk_2       truth_in_seeds=True  G(truth)=0.00 G_rank=25 deg(truth)= 0 | top G: ts-preserve-other-service=2.83, ts-preserve-service=2.83, ts-seat-service=2.33
re2tt_ts-auth-service_disk_3       truth_in_seeds=True  G(truth)=0.00 G_rank= 1 deg(truth)= 0 | top G: ts-admin-basic-info-service=0.00, ts-admin-order-service=0.00, ts-admin-route-service=0.00
re2tt_ts-auth-service_mem_1        truth_in_seeds=True  G(truth)=0.00 G_rank=26 deg(truth)= 0 | top G: ts-food-service=2.00, ts-order-other-service=2.00, ts-order-service=2.00
re2tt_ts-auth-service_mem_2        truth_in_seeds=True  G(truth)=0.00 G_rank=25 deg(truth)= 0 | top G: ts-preserve-other-service=2.50, ts-preserve-service=2.50, ts-travel-service=2.50
re2tt_ts-auth-service_mem_3        truth_in_seeds=True  G(truth)=0.00 G_rank=25 deg(truth)= 0 | top G: ts-preserve-other-service=2.83, ts-seat-service=2.83, ts-basic-service=2.83
re2tt_ts-train-service_socket_1    truth_in_seeds=True  G(truth)=0.50 G_rank=22 deg(truth)= 3 | top G: ts-travel-service=2.00, ts-travel2-service=2.00, ts-basic-service=1.33
re2tt_ts-train-service_socket_2    truth_in_seeds=True  G(truth)=1.50 G_rank= 9 deg(truth)= 3 | top G: ts-travel-service=2.50, ts-order-other-service=2.00, ts-preserve-other-service=2.00
re2tt_ts-train-service_socket_3    truth_in_seeds=True  G(truth)=1.25 G_rank=21 deg(truth)= 3 | top G: ts-travel-service=3.33, ts-travel2-service=2.83, ts-order-service=2.50
re2tt_ts-travel-service_cpu_1      truth_in_seeds=True  G(truth)=1.00 G_rank=21 deg(truth)= 8 | top G: ts-food-service=2.33, ts-seat-service=2.33, ts-preserve-service=2.00
re2tt_ts-travel-service_cpu_2      truth_in_seeds=True  G(truth)=1.50 G_rank=11 deg(truth)= 8 | top G: ts-preserve-service=3.00, ts-preserve-other-service=2.50, ts-order-service=2.00
re2tt_ts-travel-service_cpu_3      truth_in_seeds=True  G(truth)=0.83 G_rank=22 deg(truth)= 8 | top G: ts-seat-service=2.33, ts-order-service=2.00, ts-inside-payment-service=1.83
re2tt_ts-travel-service_delay_1    truth_in_seeds=True  G(truth)=3.00 G_rank= 1 deg(truth)= 8 | top G: ts-preserve-service=3.00, ts-travel-service=3.00, ts-travel2-service=3.00
re2tt_ts-travel-service_delay_2    truth_in_seeds=True  G(truth)=3.00 G_rank= 1 deg(truth)= 8 | top G: ts-preserve-service=3.00, ts-travel-service=3.00, ts-travel2-service=3.00
re2tt_ts-travel-service_delay_3    truth_in_seeds=True  G(truth)=3.00 G_rank= 1 deg(truth)= 8 | top G: ts-preserve-service=3.00, ts-travel-service=3.00, ts-travel2-service=3.00
re2tt_ts-travel-service_loss_1     truth_in_seeds=False G(truth)=0.00 G_rank= 1 deg(truth)= 8 | top G: ts-admin-basic-info-service=0.00, ts-admin-order-service=0.00, ts-admin-route-service=0.00
re2tt_ts-travel-service_loss_2     truth_in_seeds=True  G(truth)=3.00 G_rank= 2 deg(truth)= 8 | top G: ts-preserve-service=3.50, ts-order-service=3.00, ts-preserve-other-service=3.00
re2tt_ts-travel-service_loss_3     truth_in_seeds=True  G(truth)=2.33 G_rank= 5 deg(truth)= 8 | top G: ts-order-service=3.00, ts-preserve-service=2.83, ts-travel2-service=2.83

truth in seeds: 17 of 18
truth rank by G alone: median=16.0 first=5
degree: truth median=5.5, top-G service median=8.0, graph median=3
```

## Notes

- Observation: `ts-auth-service` is the only isolated node of
  `configs/graph_v1.json` (no cross-service edge). Its G is 0 in every case,
  and connected services with G > 0 displace it: the six auth validation
  cases are rank 1 under B2 and rank 3 to 5 under B3.
- Observation: the ground-truth service is in the seed set in 17 of 18
  cases; G reorders the set and rarely adds candidates.
- Observation: G alone ranks the truth first in 5 of 18 cases (median rank
  16). Services at the top of G have a median degree of 8 (graph median 3,
  truth median 5.5); `preserve`, `travel`, `order` and `seat` services lead G
  across cases with different targets.
- Interpretation (unverified): G behaves like a centrality score rather than
  a source indicator. Why auth has no edges (calls not traced, or a different
  call path) was not examined.
- The v1 rules are unchanged; B3 stays as defined.