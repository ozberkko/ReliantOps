# RCA B2 (telemetry only) on the validation split

Development result, 18 validation cases; the test split is not loaded.
Rule: `rca_rule_v1.md`, written before this result. Script:
`scripts/run_rca_b2.py`. 68 candidates, window [t0, t0 + 720], evidence from
the frozen z-score deviation table.

## Output

```
candidates=68 validation cases=18
re2tt_ts-auth-service_disk_1       rank= 1 top3=['ts-auth-service', 'ts-cancel-service', 'ts-admin-travel-service']
re2tt_ts-auth-service_disk_2       rank= 1 top3=['ts-auth-service', 'ts-config-service', 'ts-payment-service']
re2tt_ts-auth-service_disk_3       rank= 1 top3=['ts-auth-service', 'ts-cancel-service', 'ts-notification-service']
re2tt_ts-auth-service_mem_1        rank= 1 top3=['ts-auth-service', 'ts-admin-travel-service', 'ts-consign-service']
re2tt_ts-auth-service_mem_2        rank= 1 top3=['ts-auth-service', 'ts-station-service', 'ts-admin-travel-service']
re2tt_ts-auth-service_mem_3        rank= 1 top3=['ts-auth-service', 'ts-config-service', 'ts-station-service']
re2tt_ts-train-service_socket_1    rank= 1 top3=['ts-train-service', 'ts-admin-travel-service', 'ts-station-mongo']
re2tt_ts-train-service_socket_2    rank= 1 top3=['ts-train-service', 'ts-admin-travel-service', 'ts-notification-service']
re2tt_ts-train-service_socket_3    rank= 2 top3=['ts-payment-service', 'ts-train-service', 'ts-consign-service']
re2tt_ts-travel-service_cpu_1      rank= 1 top3=['ts-travel-service', 'ts-food-map-service', 'ts-config-service']
re2tt_ts-travel-service_cpu_2      rank= 1 top3=['ts-travel-service', 'ts-food-service', 'ts-user-service']
re2tt_ts-travel-service_cpu_3      rank= 1 top3=['ts-travel-service', 'ts-payment-service', 'ts-ticket-office-service']
re2tt_ts-travel-service_delay_1    rank= 1 top3=['ts-travel-service', 'ts-admin-travel-service', 'ts-food-service']
re2tt_ts-travel-service_delay_2    rank= 1 top3=['ts-travel-service', 'ts-admin-travel-service', 'ts-food-service']
re2tt_ts-travel-service_delay_3    rank= 1 top3=['ts-travel-service', 'ts-admin-travel-service', 'ts-food-service']
re2tt_ts-travel-service_loss_1     rank=13 top3=['ts-admin-route-service', 'ts-rebook-service', 'ts-admin-user-service']
re2tt_ts-travel-service_loss_2     rank= 4 top3=['ts-admin-travel-service', 'ts-food-service', 'ts-seat-service']
re2tt_ts-travel-service_loss_3     rank= 3 top3=['ts-admin-travel-service', 'ts-seat-service', 'ts-travel-service']

B0       n=-- top1=0.01 top3=0.04 hit5=0.07 avg5=0.04 mrr=0.071
B2 all   n=18 top1=0.78 top3=0.89 hit5=0.94 avg5=0.88 mrr=0.842
B2 cpu   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 delay n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 disk  n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 loss  n= 3 top1=0.00 top3=0.33 hit5=0.67 avg5=0.33 mrr=0.220
B2 mem   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 socketn= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
```

## Notes

- Observation: B2 Top-1 0.78 (14 of 18), Top-3 0.89, Hit@5 0.94, Avg@5 0.88,
  MRR 0.842; chance (B0, closed form) Top-1 0.01, MRR 0.071.
- Observation: cpu, delay, disk and mem are 3 of 3 at rank 1; socket 2 of 3
  at rank 1; loss ranks 13, 4 and 3.
- cpu is ranked first in all three cases although the z-score detector missed
  them in H1: the ranking compares services within a window and needs no
  threshold, and the injection time is an input (as in RCAEval).
- Only three distinct target services occur in validation (auth, train,
  travel), three cases per family. A single case changes a family rate by 0.33.
- Ceiling: with 14 of 18 cases at rank 1 there is little room for B3; a
  10-point Top-1 difference is about two cases. Input for the Week 13 power
  analysis.
- Interpretation (unverified): `ts-admin-travel-service` appears often in
  the top three of the travel cases; the relation to `ts-travel-service` was
  not examined.
- No parameter, window or fusion rule is changed in response.