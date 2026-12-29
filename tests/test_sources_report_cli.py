"""Loading experiments, rendering, and the CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from abtest import analysis, cli, report, sources
from abtest.cli import main


def test_load_json(exp_json: Path) -> None:
    control, variants = sources.load(exp_json)
    assert control.name == "control" and [v.name for v in variants] == ["treatment", "flat"]


def test_load_csv(exp_csv: Path) -> None:
    control, variants = sources.load(exp_csv)
    assert control.name == "control" and {v.name for v in variants} == {"treatment", "flat"}


def test_load_missing_field(tmp_path: Path) -> None:
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"control": {"name": "c", "visitors": 10}}), encoding="utf-8")
    with pytest.raises(ValueError, match="missing field"):
        sources.load(p)


def test_render_formats(exp_json: Path) -> None:
    control, variants = sources.load(exp_json)
    comps = analysis.analyze(control, variants)
    assert "variants vs control" in report.render(comps, "text")
    assert json.loads(report.render(comps, "json"))["summary"]["winner"] == "treatment"
    assert report.render(comps, "csv").startswith("variant,control_rate,")
    assert "Winner" in report.render(comps, "markdown")


def test_render_empty() -> None:
    assert "No variants" in report.render([], "markdown")
    assert "no variants" in report.render([], "text")


def test_dashboard(exp_json: Path) -> None:
    control, variants = sources.load(exp_json)
    comps = analysis.analyze(control, variants)
    html = report.dashboard_html(comps, control.rate, title="Exp")
    assert html.startswith("<!doctype html>") and "Exp" in html and "treatment" in html


def test_cli_analyze(exp_json: Path, tmp_path: Path) -> None:
    out = tmp_path / "a.json"
    assert main(["analyze", str(exp_json), "-f", "json", "-o", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["summary"]["winner"] == "treatment"


def test_cli_analyze_gate(exp_json: Path, tmp_path: Path) -> None:
    assert main(["analyze", str(exp_json), "--gate"]) == 0  # treatment wins
    flat = tmp_path / "flat.json"
    flat.write_text(
        json.dumps(
            {
                "control": {"name": "control", "visitors": 2000, "conversions": 200},
                "variants": [{"name": "v", "visitors": 2000, "conversions": 203}],
            }
        ),
        encoding="utf-8",
    )
    assert main(["analyze", str(flat), "--gate"]) == 1  # nothing significant


def test_cli_analyze_missing(tmp_path: Path) -> None:
    assert main(["analyze", str(tmp_path / "nope.json")]) == 2


def test_cli_dashboard(exp_json: Path, tmp_path: Path) -> None:
    out = tmp_path / "d.html"
    assert main(["dashboard", str(exp_json), "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8").startswith("<!doctype html>")
    assert main(["dashboard", str(tmp_path / "nope.json"), "-o", str(tmp_path / "x.html")]) == 2


def test_cli_simulate(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["simulate", "--trials", "100", "--n", "3000"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert "false_positive_rate" in out["aa"] and "power" in out["ab"]


def test_cli_measure(tmp_path: Path) -> None:
    assert main(["measure", "--bench", str(tmp_path / "b"), "--out", str(tmp_path / "r"), "--no-figure"]) == 0
    assert (tmp_path / "r" / "measure.json").exists()


def test_emit_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    cli._emit("x\n", None)
    assert capsys.readouterr().out == "x\n"
