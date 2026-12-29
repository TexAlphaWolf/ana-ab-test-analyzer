# Limitations

- **Conversion (binomial) metrics only.** `abtest` tests proportions. Continuous metrics (revenue,
  time on page) need a t-test or a bootstrap, which are out of scope.
- **A fixed-horizon test.** The z-test assumes you analyze once, at a planned sample size. "Peeking"
  repeatedly and stopping at significance inflates the false-positive rate; use a sequential method for
  that. The lab measures the fixed-horizon false-positive rate, not a peeking one.
- **Each variant vs control independently.** With many variants the per-comparison alpha is not
  corrected for multiplicity; apply your own correction when testing several arms.
- **Two-sided only.** The test reports a two-sided p-value; there is no one-sided mode.
- **No sample-size / power calculator.** The tool analyzes observed data; it does not plan the
  experiment size. The lab does report empirical power for a chosen effect and size.
- **Normal approximation.** The z-test uses the large-sample normal approximation to the binomial; for
  very small samples or extreme rates an exact (Fisher) test is more appropriate.
