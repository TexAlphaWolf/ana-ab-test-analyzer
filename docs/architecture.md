# Architecture

```
     experiment.json / .csv
              |
              v
         sources.load                 stats.py (erfc normal CDF/SF, Acklam inverse)
              |                              |
              v                              v
        (control, [variant])  --->   analysis.compare  --->  Comparison
                                           |                     |
                                     analysis.analyze       analysis.winner
                                           |
          +--------------------------------+--------------------------------+
          v                                v                                v
     report.render                 report.dashboard_html               cli (--gate)
   text/json/csv/md                    HTML dashboard

   sim.py: simulate_aa / simulate_ab  ->  Monte-Carlo validation (the lab)
```

## Modules

- **`model.py`** — `Variant` (visitors/conversions, with validation and a `rate`) and `Comparison`
  (the full result of one variant-vs-control test).
- **`stats.py`** — the standalone normal CDF/SF (`math.erfc`) and inverse normal (Acklam). No NumPy or
  SciPy.
- **`analysis.py`** — `compare` (the z-test and CI), `analyze` (every variant vs control), `winner`.
- **`sources.py`** — load an experiment from JSON or CSV.
- **`report.py`** — render comparisons as text/JSON/CSV/Markdown or a standalone HTML dashboard.
- **`sim.py`** — Monte-Carlo the real `compare` under the null and under an effect (the lab).
- **`cli.py`** — the `abtest` command: `analyze`, `dashboard`, `simulate`, `measure`.
- **`measure.py`** — the reproducible measurement (and SciPy cross-check) behind `docs/results`.

## Why its own statistics

The hypothesis test needs only the normal distribution, so `stats.py` implements the CDF/SF with
`math.erfc` and the quantile with Acklam's rational approximation. That keeps the core dependency-free
and fully deterministic — every number is a pure function of the counts — while the measurement proves
those functions match SciPy to ~1e-9. SciPy and NumPy appear only in the optional `measure` extra, for
the cross-check, the figure and the simulation lab.
