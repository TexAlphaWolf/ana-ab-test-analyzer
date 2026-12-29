# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-28

### Added

- Two-proportion z-test comparing each variant to the control: absolute and relative lift, z,
  two-sided p-value, and a confidence interval on the absolute lift.
- Self-contained normal CDF/SF (`math.erfc`) and inverse normal (Acklam), cross-checked against SciPy.
- Experiment loading from JSON or CSV; a named winner and an `analyze --gate` with CI exit codes.
- Reports as text, JSON, CSV, Markdown or a standalone HTML dashboard.
- Reproducible measurement (`abtest measure`) and `docs/results`.
- A Monte-Carlo validity lab (`abtest simulate`): false-positive rate under the null and power under an
  effect, run in a container.
