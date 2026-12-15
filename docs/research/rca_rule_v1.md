# RCA Rule v1 (B0, B2, temporal component)

Written before any ranking was computed. Graph component: Week 11.

- Candidates: the 68 service prefixes of `re2tt_features_v1.json`, the same
  set for every method. A service without usable columns gets evidence 0.
- Ground truth: the service in the case name (`re2tt_<service>_<fault>_<n>`),
  read only by the evaluator. RCA functions receive metric values and times,
  never the case name.
- Window: [t0, t0 + 720] (721 rows), with the injection time as input as in
  RCAEval. Identical for all methods. RQ2 is therefore not confounded by
  detection misses.
- Evidence table: the deviation table (service columns x time) of the frozen
  z-score detector, reference = pooled calibration pre-windows
  (`baseline_tau_v1.json`, `ZScoreDetector._deviation`).
- B2 (telemetry only): score of a service = maximum absolute z-score over
  its columns and over the window.
- Temporal component T: onset of a service = first time step in the window
  where its deviation reaches tau = 17.9714 (frozen H1 threshold, no new
  parameter); earlier onset ranks higher; services without onset rank after
  all services with an onset.
- Fusion (ablation A1, telemetry + temporal; not a B-number): reciprocal rank
  fusion of the B2 ranking and the T ranking, score = sum 1/(60 + rank).
  k = 60 is the conventional constant and is not tuned. B3 adds the graph
  component in Week 11 with the same fusion.
- Ties: higher score first, then alphabetical service name.
- B0: expected values of a uniformly random ranking of the 68 candidates:
  Top-k = min(k, 68)/68, MRR = H_68/68; no seed needed.
- Metrics: Top-1, Top-3, MRR, Hit@5, Avg@5 (Protocol Section 5.2), over all
  evaluated cases, plus per fault family descriptively. A case without a
  valid ranking stays in the denominator with zero.
- Evaluated cases: validation split (18). The test split stays closed until
  Week 14.
- Limits: a service with more columns has more chances for a high maximum;
  not corrected. The evidence is deviation, not causality.

- Amendment, written before any temporal or fused result was computed: in
  fusion, tied services share one rank (1 + number of services with a
  strictly better score), so that the many services without an onset do not
  receive arbitrary alphabetical ranks. Final rankings still break ties
  alphabetically.
