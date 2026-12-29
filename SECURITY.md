# Security Policy

## Reporting

Please report security issues privately via GitHub's "Report a vulnerability" (Security tab) rather
than opening a public issue. I aim to respond within a few days.

## Notes on scope

- **No network, no execution.** `abtest` reads a local JSON or CSV experiment file and writes a report.
  It opens no network connection and runs no external process.
- **Untrusted input.** Experiment files are parsed with the standard library (`json`, `csv`); the
  optional YAML path uses `yaml.safe_load`. All strings rendered into the HTML dashboard are
  HTML-escaped. Malformed counts (negative, or conversions above visitors) are rejected with a clear
  error.
- **Determinism.** Given the same counts the output is identical; the only randomness is in the
  optional simulation lab, which is seeded.

## Supported versions

Fixes land on the latest `1.x` release.
