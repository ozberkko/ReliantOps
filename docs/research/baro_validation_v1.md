# BARO (official run) on the validation split

Official rankings from the reproduced run (`baro_reproduction_gate_v1.md`),
validation cases only, scored with our evaluator
(`scripts/eval_baro_official.py`). Test-split files were not read.

## Output

```
re2tt_ts-auth-service_disk_1       rank=1
re2tt_ts-auth-service_disk_2       rank=1
re2tt_ts-auth-service_disk_3       rank=1
re2tt_ts-auth-service_mem_1        rank=1
re2tt_ts-auth-service_mem_2        rank=1
re2tt_ts-auth-service_mem_3        rank=1
re2tt_ts-train-service_socket_1    rank=1
re2tt_ts-train-service_socket_2    rank=1
re2tt_ts-train-service_socket_3    rank=1
re2tt_ts-travel-service_cpu_1      rank=6
re2tt_ts-travel-service_cpu_2      rank=3
re2tt_ts-travel-service_cpu_3      rank=2
re2tt_ts-travel-service_delay_1    rank=8
re2tt_ts-travel-service_delay_2    rank=9
re2tt_ts-travel-service_delay_3    rank=11
re2tt_ts-travel-service_loss_1     rank=11
re2tt_ts-travel-service_loss_2     rank=25
re2tt_ts-travel-service_loss_3     rank=2

BARO all    n=18 top1=0.50 top3=0.67 hit5=0.67 avg5=0.62 mrr=0.609
BARO cpu    n= 3 top1=0.00 top3=0.67 hit5=0.67 avg5=0.47 mrr=0.333
BARO delay  n= 3 top1=0.00 top3=0.00 hit5=0.00 avg5=0.00 mrr=0.109
BARO disk   n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
BARO loss   n= 3 top1=0.00 top3=0.33 hit5=0.33 avg5=0.27 mrr=0.210
BARO mem    n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
BARO socket n= 3 top1=1.00 top3=1.00 hit5=1.00 avg5=1.00 mrr=1.000
```

## Notes

- Observation: BARO Top-1 0.50, Top-3 0.67, Hit@5 0.67, Avg@5 0.62,
  MRR 0.609; B2 Top-1 0.78, MRR 0.842; B3 Top-1 0.39, MRR 0.573.
- Observation: BARO ranks the target first in all disk, mem and socket
  cases and has difficulty with the nine travel cases (ranks 2 to 25).
- Not an equal-condition comparison: BARO uses 600 rows before and 600 rows
  after injection and the case's own pre-window as reference; B2 uses the
  721-row post window and the pooled calibration pre-windows; the candidate
  sets may differ.
- Three target services and three cases per family; no superiority claim.