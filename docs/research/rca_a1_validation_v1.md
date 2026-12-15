# RCA B2, temporal component T and ablation A1 on validation

Development result, 18 validation cases; the test split is not loaded.
Rule: `rca_rule_v1.md` (including the tie-sharing amendment written before
any fused result). Script: `scripts/run_rca_a1.py`. A1 is an ablation
(telemetry + temporal), not a B-number.

## Output

```
candidates=68 validation cases=18
re2tt_ts-auth-service_disk_1       B2=  1 T=  1 A1=  1 onset_services=1
re2tt_ts-auth-service_disk_2       B2=  1 T=  1 A1=  1 onset_services=1
re2tt_ts-auth-service_disk_3       B2=  1 T=  1 A1=  1 onset_services=4
re2tt_ts-auth-service_mem_1        B2=  1 T=  1 A1=  1 onset_services=14
re2tt_ts-auth-service_mem_2        B2=  1 T=  1 A1=  1 onset_services=14
re2tt_ts-auth-service_mem_3        B2=  1 T=  1 A1=  1 onset_services=13
re2tt_ts-train-service_socket_1    B2=  1 T=  1 A1=  1 onset_services=1
re2tt_ts-train-service_socket_2    B2=  1 T=  1 A1=  1 onset_services=1
re2tt_ts-train-service_socket_3    B2=  2 T=  1 A1=  2 onset_services=2
re2tt_ts-travel-service_cpu_1      B2=  1 T= 60 A1=  1 onset_services=0
re2tt_ts-travel-service_cpu_2      B2=  1 T= 60 A1=  1 onset_services=0
re2tt_ts-travel-service_cpu_3      B2=  1 T= 60 A1=  1 onset_services=0
re2tt_ts-travel-service_delay_1    B2=  1 T=  3 A1=  2 onset_services=5
re2tt_ts-travel-service_delay_2    B2=  1 T=  3 A1=  2 onset_services=5
re2tt_ts-travel-service_delay_3    B2=  1 T=  2 A1=  2 onset_services=5
re2tt_ts-travel-service_loss_1     B2= 13 T= 60 A1= 13 onset_services=4
re2tt_ts-travel-service_loss_2     B2=  4 T= 60 A1=  4 onset_services=0
re2tt_ts-travel-service_loss_3     B2=  3 T= 60 A1=  3 onset_services=1

B0         n=-- top1=0.01 top3=0.04 hit5=0.07 avg5=0.04 mrr=0.071
B2 all     n=18 top1=0.78 top3=0.89 hit5=0.94 avg5=0.88 mrr=0.842
T all      n=18 top1=0.50 top3=0.67 hit5=0.67 avg5=0.61 mrr=0.570
A1 all     n=18 top1=0.61 top3=0.89 hit5=0.94 avg5=0.84 mrr=0.759
B2 cpu     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
T cpu      n= 3 top1=0.00 top3=0.00 hit5=0.00 avg5=0.00 mrr=0.017
A1 cpu     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 delay   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
T delay    n= 3 top1=0.00 top3=1.00 hit5=1.00 avg5=0.67 mrr=0.389
A1 delay   n= 3 top1=0.00 top3=1.00 hit5=1.00 avg5=0.80 mrr=0.500
B2 disk    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
T disk     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 disk    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 loss    n= 3 top1=0.00 top3=0.33 hit5=0.67 avg5=0.33 mrr=0.220
T loss     n= 3 top1=0.00 top3=0.00 hit5=0.00 avg5=0.00 mrr=0.017
A1 loss    n= 3 top1=0.00 top3=0.33 hit5=0.67 avg5=0.33 mrr=0.220
B2 mem     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
T mem      n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 mem     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 socket  n= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
T socket   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 socket  n= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
```

## Notes

- Observation: B2 and B0 repeat the earlier result exactly (B2 Top-1 0.78,
  MRR 0.842). T alone: Top-1 0.50, MRR 0.570. A1: Top-1 0.61, Top-3 0.89,
  Hit@5 0.94, Avg@5 0.84, MRR 0.759, below B2 on Top-1, Avg@5 and MRR.
- Observation: the difference between A1 and B2 comes from the three
  `travel delay` cases (B2 rank 1, A1 rank 2); with three replicates of one
  service group this is effectively one observation.
- Observation: for `travel cpu` and for most loss cases no service reaches
  tau in the window (onset_services = 0), T is uninformative and A1 equals B2.
- Interpretation (unverified): tau = 17.97 was calibrated for the maximum
  over all 337 columns and is high for a single service; latency
  deviations may reach tau first in neighbouring services.
- No threshold, fusion or onset definition is changed in response. A
  different temporal definition would be a labelled post-hoc variant, run
  once, reported next to this result.
- Consequence for B3 (Week 11): B3 uses the same T; graph evidence must
  compensate for the temporal component for B3 to exceed B2.