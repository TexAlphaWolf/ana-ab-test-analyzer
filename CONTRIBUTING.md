# Contributing

Thanks for your interest!

## Development

```
pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy
pytest --cov
```

All of the above run in CI across Python 3.11-3.14 (Linux) and on Windows. The `measure` extra adds
matplotlib, SciPy and NumPy for the figure, the cross-check and the simulation lab; the Docker and lab
jobs build the images and run the end-to-end flows.

## Guidelines

- Keep the core (`stats.py`, `analysis.py`) free of NumPy/SciPy — those belong to the `measure` extra
  (cross-check, figure, lab) only.
- Add or update a test for every behavioural change; coverage must stay at or above 90%.
- If you change what `measure` reports, regenerate `docs/results` (`abtest measure`) so the docs tests
  pass.
- Conventional, present-tense commit messages.
