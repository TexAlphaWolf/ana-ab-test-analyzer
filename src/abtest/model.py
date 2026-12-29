"""Core data types: a variant, and the result of comparing one variant to the control."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Variant:
    """One arm of an experiment: how many users saw it and how many converted."""

    name: str
    visitors: int
    conversions: int

    def __post_init__(self) -> None:
        if self.visitors < 0 or self.conversions < 0:
            raise ValueError("visitors and conversions must be non-negative")
        if self.conversions > self.visitors:
            raise ValueError("conversions cannot exceed visitors")

    @property
    def rate(self) -> float:
        return self.conversions / self.visitors if self.visitors else 0.0


@dataclass(frozen=True)
class Comparison:
    """A variant compared to the control via a two-proportion z-test."""

    variant: str
    control_rate: float
    variant_rate: float
    abs_lift: float  # variant_rate - control_rate
    rel_lift: float  # abs_lift / control_rate
    z: float
    p_value: float
    ci_low: float  # confidence interval on abs_lift
    ci_high: float
    significant: bool

    def to_dict(self) -> dict[str, object]:
        return {
            "variant": self.variant,
            "control_rate": round(self.control_rate, 6),
            "variant_rate": round(self.variant_rate, 6),
            "abs_lift": round(self.abs_lift, 6),
            "rel_lift": round(self.rel_lift, 6),
            "z": round(self.z, 6),
            "p_value": round(self.p_value, 6),
            "ci_low": round(self.ci_low, 6),
            "ci_high": round(self.ci_high, 6),
            "significant": self.significant,
        }
