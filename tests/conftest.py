"""Shared fixtures: an experiment in JSON and CSV form."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

EXPERIMENT = {
    "control": {"name": "control", "visitors": 10000, "conversions": 1000},
    "variants": [
        {"name": "treatment", "visitors": 10000, "conversions": 1150},
        {"name": "flat", "visitors": 10000, "conversions": 1005},
    ],
}


@pytest.fixture
def exp_json(tmp_path: Path) -> Path:
    p = tmp_path / "exp.json"
    p.write_text(json.dumps(EXPERIMENT), encoding="utf-8")
    return p


@pytest.fixture
def exp_csv(tmp_path: Path) -> Path:
    p = tmp_path / "exp.csv"
    p.write_text(
        "name,visitors,conversions\ncontrol,10000,1000\ntreatment,10000,1150\nflat,10000,1005\n",
        encoding="utf-8",
    )
    return p
