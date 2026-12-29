# Method

## The experiment

An experiment is a control variant plus one or more test variants, each a count of `visitors` and
`conversions`:

```json
{"control": {"name": "control", "visitors": 10000, "conversions": 1000},
 "variants": [{"name": "treatment", "visitors": 10000, "conversions": 1150}]}
```

CSV with a `name,visitors,conversions` header works too; the row named `control` (or the first) is the
control. The conversion rate of a variant is `conversions / visitors`.

## Two-proportion z-test

For a variant against the control, with rates `r_c` and `r_t`:

- **absolute lift** `r_t - r_c`, **relative lift** `(r_t - r_c) / r_c`.
- **z-statistic** from the pooled proportion `p = (x_c + x_t) / (n_c + n_t)`:

  ```
  SE_pooled = sqrt( p (1 - p) (1/n_c + 1/n_t) )
  z          = (r_t - r_c) / SE_pooled
  ```

- **p-value**, two-sided: `2 * P(Z > |z|)`, where the normal tail uses `math.erfc`.
- **significant** when `p < alpha` (default 0.05).

The pooled standard error is the standard choice for the hypothesis test (it assumes the null, that
both arms share one rate).

## Confidence interval

The interval is reported on the **absolute lift**, using the *unpooled* standard error (it does not
assume the null):

```
SE_unpooled = sqrt( r_c (1 - r_c)/n_c + r_t (1 - r_t)/n_t )
CI          = (r_t - r_c) ± z_crit * SE_unpooled
```

`z_crit` is the inverse normal CDF at `1 - (1 - conf)/2` (≈1.96 for 95%), from Acklam's approximation.

## The winner and the gate

The **winner** is the significant variant with the largest positive absolute lift, or none. `analyze
--gate` exits `1` when there is no winner, `2` on a usage error (such as a missing file), and `0`
otherwise — so an experiment readout can fail an automated check until a variant clearly wins.

## Measurement and validation

Two independent checks back the statistics:

- **`abtest measure`** compares the normal functions to SciPy, works a known z-test (cross-checking z
  and p against SciPy), and scores the significance decision on labelled experiments. Being built from
  fixed inputs, the numbers are identical on every machine.
- **The Monte-Carlo lab** (`abtest simulate`) runs thousands of simulated experiments through the real
  `compare` function: under the null (A/A) the rejection rate should sit near `alpha`; under a real
  effect (A/B) it should be high (power). This validates the end-to-end behaviour empirically.
