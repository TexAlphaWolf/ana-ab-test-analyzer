"""The normal functions and the two-proportion analysis."""

from __future__ import annotations

import math

import pytest

from abtest import analysis, stats
from abtest.model import Variant


def test_norm_cdf_sf_symmetry() -> None:
    assert abs(stats.norm_cdf(0.0) - 0.5) < 1e-12
    assert abs(stats.norm_sf(0.0) - 0.5) < 1e-12
    assert abs(stats.norm_cdf(1.96) - 0.975) < 1e-3
    assert abs(stats.norm_cdf(2.0) + stats.norm_sf(2.0) - 1.0) < 1e-12


def test_norm_ppf_roundtrip() -> None:
    for p in (0.01, 0.1, 0.5, 0.9, 0.975, 0.99):
        assert abs(stats.norm_cdf(stats.norm_ppf(p)) - p) < 1e-6
    assert abs(stats.norm_ppf(0.975) - 1.959963985) < 1e-6


def test_norm_ppf_domain() -> None:
    with pytest.raises(ValueError, match=r"in \(0, 1\)"):
        stats.norm_ppf(0.0)
    with pytest.raises(ValueError, match=r"in \(0, 1\)"):
        stats.norm_ppf(1.0)


def test_compare_lift_and_significance() -> None:
    c = analysis.compare(Variant("control", 2000, 200), Variant("v", 2000, 250))
    assert abs(c.abs_lift - 0.025) < 1e-12
    assert abs(c.rel_lift - 0.25) < 1e-12
    assert c.z > 0 and 0 < c.p_value < 0.05 and c.significant
    assert c.ci_low < c.abs_lift < c.ci_high


def test_compare_identical_arms() -> None:
    c = analysis.compare(Variant("control", 3000, 300), Variant("v", 3000, 300))
    assert c.z == 0.0 and abs(c.p_value - 1.0) < 1e-12 and not c.significant


def test_compare_zero_control_rate() -> None:
    c = analysis.compare(Variant("control", 1000, 0), Variant("v", 1000, 10))
    assert c.rel_lift == 0.0 and math.isfinite(c.z)


def test_variant_validation() -> None:
    with pytest.raises(ValueError, match="cannot exceed"):
        Variant("x", 10, 11)
    with pytest.raises(ValueError, match="non-negative"):
        Variant("x", -1, 0)
    assert Variant("x", 0, 0).rate == 0.0


def test_analyze_and_winner() -> None:
    control = Variant("control", 10000, 1000)
    comps = analysis.analyze(
        control, [Variant("up", 10000, 1200), Variant("flat", 10000, 1005), Variant("empty", 0, 0)]
    )
    assert [c.variant for c in comps] == ["up", "flat"]  # zero-visitor dropped
    win = analysis.winner(comps)
    assert win is not None and win.variant == "up"


def test_analyze_empty_control() -> None:
    with pytest.raises(ValueError, match="no visitors"):
        analysis.analyze(Variant("control", 0, 0), [Variant("v", 100, 10)])


def test_winner_none_when_not_significant() -> None:
    control = Variant("control", 2000, 200)
    comps = analysis.analyze(control, [Variant("v", 2000, 205)])
    assert analysis.winner(comps) is None
