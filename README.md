# ana-ab-test-analyzer

`abtest` analyzes an A/B conversion experiment: it compares each variant to the control with a
two-proportion z-test and reports the lift, a confidence interval, the p-value and whether the result
is significant — then names a winner. The statistics are self-contained (standard library only) and
deterministic, so the whole analysis is unit-tested without any numeric dependency, and a Monte-Carlo
lab checks that the test behaves correctly under the null and has power under a real effect.

```
abtest analyze experiment.json              # text report; names a winner
abtest analyze experiment.csv -f markdown
abtest analyze experiment.json --gate       # exit 1 if no variant significantly beats control
abtest dashboard experiment.json -o ab.html
```

An experiment is control + variants, each with `visitors` and `conversions`, in JSON or CSV.

## What it does

- **Two-proportion z-test.** For each variant vs the control: absolute and relative lift, a z-statistic
  from the pooled proportion, a two-sided p-value, and a confidence interval on the absolute lift from
  the unpooled standard error.
- **A named winner.** The significant variant with the largest positive lift, or none.
- **A gate.** `analyze --gate` exits non-zero when no variant beats the control significantly, so it
  fits an automated experiment-readout job. Reports render as text, JSON, CSV, Markdown or an HTML
  dashboard.
- **Its own statistics.** The normal CDF/SF (via `math.erfc`) and the inverse normal (Acklam's
  approximation) are implemented here and cross-checked against SciPy in the measurement — the tool
  itself needs no SciPy or NumPy.

## Measured behaviour

Reproduce with `abtest measure` (see [docs/results](docs/results/measure.md)):

- **Normal functions** match SciPy to within **1.6e-09**.
- **Worked z-test:** control 10% vs variant 12.5% on 2000 users each gives z = **2.502**, two-sided
  p = **0.0124**; lift and p cross-check against SciPy (4/4).
- **Decision accuracy:** over six labelled experiments (three real effects, three null) the
  significance call has precision **100%** and recall **100%**.
- **Regression trap:** **5/5** edge cases hold (zero-visitor variant dropped, conversions bounded,
  identical arms give p = 1, empty control errors, zero control rate is division-safe).

![measurement](docs/results/measure.png)

## Lab

[`lab/`](lab/) builds a container that Monte-Carlos the shipping test: 3000 A/A experiments (both arms
equal) and 3000 A/B experiments (a real 2-point effect). It asserts the A/A rejection rate stays near
the 0.05 significance level and that the A/B power is high — an empirical check that the test is
correctly calibrated. Seeds are fixed, so the run is reproducible. See [`lab/run_lab.sh`](lab/run_lab.sh).

## Install

```
pip install -e .             # core (standard library only)
pip install -e ".[measure]"  # + matplotlib, scipy, numpy for the figure, cross-checks and the lab
```

## Documentation

- [Method](docs/method.md) — the z-test, the confidence interval, and how the results are measured.
- [Architecture](docs/architecture.md) — modules and data flow.
- [Limitations](docs/limitations.md) — scope and caveats.

## License

MIT — see [LICENSE](LICENSE).
