"""Monte-Carlo validation of the test: false-positive rate under the null, and power under an effect.

Sampling uses numpy (available with the ``measure`` extra); each simulated experiment is scored with
the real :func:`abtest.analysis.compare`, so the simulation validates the shipping code, not a copy.
"""

from __future__ import annotations

from abtest.analysis import compare
from abtest.model import Variant


def _rejections(control_rate: float, variant_rate: float, trials: int, n: int, alpha: float, seed: int) -> int:
    import numpy as np

    rng = np.random.default_rng(seed)
    c_conv = rng.binomial(n, control_rate, trials)
    t_conv = rng.binomial(n, variant_rate, trials)
    hits = 0
    for cc, tc in zip(c_conv.tolist(), t_conv.tolist(), strict=True):
        comp = compare(Variant("control", n, cc), Variant("variant", n, tc), alpha=alpha)
        if comp.significant:
            hits += 1
    return hits


def simulate_aa(
    trials: int = 2000, n: int = 5000, rate: float = 0.1, alpha: float = 0.05, seed: int = 7
) -> dict[str, float]:
    """Run ``trials`` A/A experiments (both arms at ``rate``); the rejection rate should be about alpha."""
    hits = _rejections(rate, rate, trials, n, alpha, seed)
    return {"trials": trials, "rejections": hits, "false_positive_rate": hits / trials, "alpha": alpha}


def simulate_ab(
    trials: int = 2000, n: int = 5000, rate: float = 0.1, effect: float = 0.02, alpha: float = 0.05, seed: int = 11
) -> dict[str, float]:
    """Run ``trials`` A/B experiments (variant at ``rate + effect``); the rejection rate is the power."""
    hits = _rejections(rate, rate + effect, trials, n, alpha, seed)
    return {"trials": trials, "rejections": hits, "power": hits / trials, "effect": effect, "alpha": alpha}
