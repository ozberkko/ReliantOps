# mmBARO reproduction gate v1

Gate, written before the run: the official command
`main.py --method mmbaro --dataset re2-tt` reproduces the published
RE2-TT Avg@5 of multi-source BARO within 0.01.

## Result

Not reproduced. The official command stops with
`ValueError: Found array with 0 sample(s)` (RobustScaler in `mmnsigma`).

## Cause (checked with `scripts/find_empty_pre_series.py`, read-only)

One of the 90 official cases, `ts-train-service_socket/1`, has no log
time-series record before injection (`logts.csv` pre = 0, post = 41); all
other series of all cases are present. The official run aborts on the first
exception, so no result is produced.

## Decision

The official code is not modified; a wrapper that skips the case would be a
local variant and is not called a reproduction (Protocol, line 118). mmBARO
is closed as not reproduced. BARO (metrics only) passed its gate and is the
external baseline (`baro_reproduction_gate_v1.md`).