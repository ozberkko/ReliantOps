# RCA methods on the validation split (B2, A0, A1, A2, B3)

Development result, 18 validation cases; the test split is not loaded.
Rule: `rca_rule_v1_graph.md`, written before this result. Script:
`scripts/run_rca_methods.py`.

## Output

```
candidates=68 validation cases=18
re2tt_ts-auth-service_disk_1       B2=  1 A0=  1 A1=  1 A2=  5 B3=  5
re2tt_ts-auth-service_disk_2       B2=  1 A0=  1 A1=  1 A2=  4 B3=  3
re2tt_ts-auth-service_disk_3       B2=  1 A0=  1 A1=  1 A2=  1 B3=  1
re2tt_ts-auth-service_mem_1        B2=  1 A0=  1 A1=  1 A2=  5 B3=  4
re2tt_ts-auth-service_mem_2        B2=  1 A0=  1 A1=  1 A2=  5 B3=  3
re2tt_ts-auth-service_mem_3        B2=  1 A0=  1 A1=  1 A2=  7 B3=  4
re2tt_ts-train-service_socket_1    B2=  1 A0=  1 A1=  1 A2=  4 B3=  3
re2tt_ts-train-service_socket_2    B2=  1 A0=  1 A1=  1 A2=  2 B3=  2
re2tt_ts-train-service_socket_3    B2=  2 A0=  2 A1=  2 A2=  3 B3=  3
re2tt_ts-travel-service_cpu_1      B2=  1 A0=  1 A1=  1 A2=  2 B3=  2
re2tt_ts-travel-service_cpu_2      B2=  1 A0=  1 A1=  1 A2=  1 B3=  1
re2tt_ts-travel-service_cpu_3      B2=  1 A0=  1 A1=  1 A2=  5 B3=  5
re2tt_ts-travel-service_delay_1    B2=  1 A0=  1 A1=  2 A2=  1 B3=  1
re2tt_ts-travel-service_delay_2    B2=  1 A0=  1 A1=  2 A2=  1 B3=  1
re2tt_ts-travel-service_delay_3    B2=  1 A0=  1 A1=  2 A2=  1 B3=  1
re2tt_ts-travel-service_loss_1     B2= 13 A0=  4 A1= 13 A2= 13 B3= 13
re2tt_ts-travel-service_loss_2     B2=  4 A0=  4 A1=  4 A2=  1 B3=  1
re2tt_ts-travel-service_loss_3     B2=  3 A0=  3 A1=  3 A2=  1 B3=  1

B0         n=-- top1=0.01 top3=0.04 hit5=0.07 avg5=0.04 mrr=0.071
B2 all     n=18 top1=0.78 top3=0.89 hit5=0.94 avg5=0.88 mrr=0.842
A0 all     n=18 top1=0.78 top3=0.89 hit5=1.00 avg5=0.90 mrr=0.852
A1 all     n=18 top1=0.61 top3=0.89 hit5=0.94 avg5=0.84 mrr=0.759
A2 all     n=18 top1=0.39 top3=0.56 hit5=0.89 avg5=0.60 mrr=0.547
B3 all     n=18 top1=0.39 top3=0.72 hit5=0.94 avg5=0.68 mrr=0.573
B2 cpu     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A0 cpu     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 cpu     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A2 cpu     n= 3 top1=0.33 top3=0.67 hit5=1.00 avg5=0.67 mrr=0.567
B3 cpu     n= 3 top1=0.33 top3=0.67 hit5=1.00 avg5=0.67 mrr=0.567
B2 delay   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A0 delay   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 delay   n= 3 top1=0.00 top3=1.00 hit5=1.00 avg5=0.80 mrr=0.500
A2 delay   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B3 delay   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
B2 disk    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A0 disk    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 disk    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A2 disk    n= 3 top1=0.33 top3=0.33 hit5=1.00 avg5=0.53 mrr=0.483
B3 disk    n= 3 top1=0.33 top3=0.67 hit5=1.00 avg5=0.60 mrr=0.511
B2 loss    n= 3 top1=0.00 top3=0.33 hit5=0.67 avg5=0.33 mrr=0.220
A0 loss    n= 3 top1=0.00 top3=0.33 hit5=1.00 avg5=0.47 mrr=0.278
A1 loss    n= 3 top1=0.00 top3=0.33 hit5=0.67 avg5=0.33 mrr=0.220
A2 loss    n= 3 top1=0.67 top3=0.67 hit5=0.67 avg5=0.67 mrr=0.692
B3 loss    n= 3 top1=0.67 top3=0.67 hit5=0.67 avg5=0.67 mrr=0.692
B2 mem     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A0 mem     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A1 mem     n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
A2 mem     n= 3 top1=0.00 top3=0.00 hit5=0.67 avg5=0.13 mrr=0.181
B3 mem     n= 3 top1=0.00 top3=0.33 hit5=1.00 avg5=0.47 mrr=0.278
B2 socket  n= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
A0 socket  n= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
A1 socket  n= 3 top1=0.67 top3=1.00 hit5=1.00 avg5=0.93 mrr=0.833
A2 socket  n= 3 top1=0.00 top3=0.67 hit5=1.00 avg5=0.60 mrr=0.361
B3 socket  n= 3 top1=0.00 top3=1.00 hit5=1.00 avg5=0.67 mrr=0.389
```

## Notes

- Observation: B0, B2 and A1 repeat the earlier results exactly. B3 Top-1
  0.39, Top-3 0.72, Hit@5 0.94, MRR 0.573 versus B2 0.78, 0.89, 0.94, 0.842.
  A2 (B2 + graph) Top-1 0.39, MRR 0.547.
- Observation: the graph component alone (A2) causes the drop; B3 is close to
  A2. The graph raises loss (Top-1 0.00 to 0.67) and lowers cpu, disk, mem
  and socket.
- Observation: restricting candidates to the 27 graph services (A0) leaves
  Top-1 at 0.78 and raises Hit@5 to 1.00 and MRR to 0.852 (loss_1 from rank
  13 to 4).
- Interpretation (unverified): G rewards services close to many anomalous
  services; the injected service may not be the centre of the anomalous set.
- Only three target services and three cases per family in validation.
- The H2 expectation (B3 above B2) is not supported on validation. No
  parameter, seed set, direction or fusion rule is changed in response; any
  alternative graph definition would be a labelled post-hoc variant, run
  once and reported next to this result.