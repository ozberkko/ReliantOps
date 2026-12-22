# BARO reproduction gate v1

Gate, written before the run: the official command must reproduce the
Avg@5 of the RCAEval paper (Table 6, RE2-TT) for the six fault families
within 0.01.

- Command: `env/bin/python main.py --method baro --dataset re2-tt` in the
  RCAEval checkout at revision `259ea4167160256a74ad30004aa3d96a998c846e`;
  RCAEval downloaded its own data (RE2-TT.zip, 2.80 GB).
- Published (README expected output): CPU 0.72, MEM 0.99, DISK 1.00,
  SOCKET 0.83, DELAY 0.63, LOSS 0.64.

## Output

```
Avg@5-CPU:   0.72
Avg@5-MEM:   0.99
Avg@5-DISK:  1.0
Avg@5-SOCKET: 0.83
Avg@5-DELAY: 0.63
Avg@5-LOSS:  0.64
```

## Result

All six families match: gate passed, BARO is reproduced with the official
procedure and official data.

## Notes

- The official run covers all 90 RE2-TT cases, which is needed to match
  the published numbers. The per-case rows of the test split were not
  inspected. BARO is not tuned by us and RCA v1 is frozen.
- The earlier local script `run_baro_re2tt_local.py` (day 21, our local
  data from Hugging Face) gives Top-1 0.59 and Avg@5 0.74, below the
  official result. It is a local experiment and is not called a
  reproduction. The cause (data version or script) is not yet determined.
- Official `simple_metrics.csv` and our `metrics.parquet` were compared for
  all 90 cases (`scripts/compare_official_metrics.py`): identical columns,
  time axis and values. The difference to the day 21 local result is not
  caused by the data.