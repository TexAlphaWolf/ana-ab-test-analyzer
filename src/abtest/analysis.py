"""Compare experiment variants to the control with a two-proportion z-test."""

from __future__ import annotations

import math
from collections.abc import Iterable

from abtest.model import Comparison, Variant
from abtest.stats import norm_ppf, norm_sf


def compare(control: Variant, variant: Variant, alpha: float = 0.05, conf: float = 0.95) -> Comparison:
    """Two-proportion z-test of ``variant`` against ``control`` (two-sided).

    The z-statistic uses the pooled proportion; the confidence interval on the absolute lift uses the
    unpooled standard error.
    """
    rc, rt = control.rate, variant.rate
    abs_lift = rt - rc
    rel_lift = abs_lift / rc if rc else 0.0

    pooled = (control.conversions + variant.conversions) / (control.visitors + variant.visitors)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / control.visitors + 1 / variant.visitors))
    z = abs_lift / se_pooled if se_pooled > 0 else 0.0
    p_value = 2 * norm_sf(abs(z))

    se_unpooled = math.sqrt(rc * (1 - rc) / control.visitors + rt * (1 - rt) / variant.visitors)
    zc = norm_ppf(1 - (1 - conf) / 2)
    ci_low, ci_high = abs_lift - zc * se_unpooled, abs_lift + zc * se_unpooled

    return Comparison(
        variant=variant.name,
        control_rate=rc,
        variant_rate=rt,
        abs_lift=abs_lift,
        rel_lift=rel_lift,
        z=z,
        p_value=p_value,
        ci_low=ci_low,
        ci_high=ci_high,
        significant=p_value < alpha,
    )


def analyze(control: Variant, variants: Iterable[Variant], alpha: float = 0.05, conf: float = 0.95) -> list[Comparison]:
    """Compare every variant to the control."""
    if control.visitors == 0:
        raise ValueError("control has no visitors")
    return [compare(control, v, alpha=alpha, conf=conf) for v in variants if v.visitors > 0]


def winner(comparisons: Iterable[Comparison]) -> Comparison | None:
    """The significant variant with the largest positive absolute lift, if any."""
    winners = [c for c in comparisons if c.significant and c.abs_lift > 0]
    return max(winners, key=lambda c: c.abs_lift) if winners else None
