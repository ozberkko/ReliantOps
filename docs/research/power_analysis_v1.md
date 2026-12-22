# Power analysis v1 (RQ2, B3 versus B2 Top-1)

Planning note; inputs come from validation, so the numbers are rough.

- Independent unit: the group (same service and fault type, 3 replicates);
  the test split has 36 cases = 12 groups, validation has 6 groups.
- Input: per-group paired Top-1 difference (B3 minus B2) on validation:
  -2/3, -1, -2/3, -2/3, 0, +2/3; standard deviation 0.611.
- Minimum detectable mean difference with 12 groups (two-sided alpha 0.05,
  power 0.80, normal approximation): about 0.49.
- Groups needed to detect the practically meaningful 0.10: about 293
  (about 880 cases).
- Consequence: the RE2-TT test split cannot support or reject a 10-point
  difference inferentially. Test results are reported descriptively with
  group-aware bootstrap intervals (10,000 replicates, protocol); no
  superiority claim from RE2-TT alone. Inferential claims for RQ3 depend on
  the laboratory design (Week 15 onward).
- Limits: the standard deviation comes from six groups in which B3 was
  clearly worse than B2; the normal approximation is optimistic for 12
  groups. A larger standard deviation or fewer independent groups lowers
  the power further.