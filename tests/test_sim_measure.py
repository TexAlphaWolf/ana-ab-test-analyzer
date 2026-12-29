"""The Monte-Carlo simulation and the measurement."""

from __future__ import annotations

from pathlib import Path

from abtest import measure, sim


def test_simulate_aa_near_alpha() -> None:
    r = sim.simulate_aa(trials=800, n=4000, rate=0.1, alpha=0.05, seed=3)
    assert 0.02 <= r["false_positive_rate"] <= 0.09  # A/A rejects at roughly alpha


def test_simulate_ab_has_power() -> None:
    r = sim.simulate_ab(trials=800, n=6000, rate=0.1, effect=0.03, alpha=0.05, seed=5)
    assert r["power"] > 0.7  # a clear effect is detected most of the time


def test_measure_components() -> None:
    assert measure.normal_vs_scipy()["ok"]
    assert measure.ztest_worked()["ok"]
    d = measure.decision()
    assert d["ok"] and d["precision"] == 1.0 and d["recall"] == 1.0
    assert measure.trap()["ok"]


def test_measure_and_outputs(tmp_path: Path) -> None:
    data = measure.measure(tmp_path / "bench")
    assert data["abtest"] == "1.0.0"
    assert (tmp_path / "bench" / "experiment.json").exists()
    head = measure.headline(data)
    assert "normal vs scipy ok" in head and "trap 5/5" in head
    md = measure.to_markdown(data)
    assert "# Measurement" in md and "Worked z-test" in md
    measure.write(data, tmp_path / "out")
    assert (tmp_path / "out" / "measure.json").exists()
    assert (tmp_path / "out" / "measure.png").stat().st_size > 5000


def test_write_no_figure(tmp_path: Path) -> None:
    measure.write(measure.measure(), tmp_path / "out", make_figure=False)
    assert not (tmp_path / "out" / "measure.png").exists()
