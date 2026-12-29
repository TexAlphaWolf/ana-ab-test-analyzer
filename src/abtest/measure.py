"""A reproducible measurement of the A/B engine: normal functions vs SciPy, a worked z-test,
decision accuracy, and a regression trap. Deterministic, so the numbers reproduce on any machine."""

from __future__ import annotations

import json
from pathlib import Path

from abtest import __version__, analysis, stats
from abtest.model import Variant


def normal_vs_scipy() -> dict[str, object]:
    """Our erfc-based normal CDF/SF and Acklam inverse against SciPy over a grid."""
    from scipy.stats import norm  # type: ignore[import-untyped]

    xs = [-3.0, -1.5, -0.5, 0.0, 0.5, 1.0, 1.96, 2.5, 3.0]
    cdf_err = max(abs(stats.norm_cdf(x) - float(norm.cdf(x))) for x in xs)
    sf_err = max(abs(stats.norm_sf(x) - float(norm.sf(x))) for x in xs)
    ps = [0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.975, 0.99]
    ppf_err = max(abs(stats.norm_ppf(p) - float(norm.ppf(p))) for p in ps)
    ok = cdf_err < 1e-6 and sf_err < 1e-6 and ppf_err < 1e-6
    return {"cdf_err": cdf_err, "sf_err": sf_err, "ppf_err": ppf_err, "ok": ok}


def ztest_worked() -> dict[str, object]:
    """Control 200/2000 (10%) vs variant 250/2000 (12.5%): known lift, z cross-checked against SciPy."""
    from scipy.stats import norm

    control, variant = Variant("control", 2000, 200), Variant("variant", 2000, 250)
    c = analysis.compare(control, variant)
    ref_p = float(2 * norm.sf(abs(c.z)))
    checks = {
        "abs_lift": abs(c.abs_lift - 0.025) < 1e-9,
        "rel_lift": abs(c.rel_lift - 0.25) < 1e-9,
        "p_matches_scipy": abs(c.p_value - ref_p) < 1e-9,
        "significant": c.significant is True,
    }
    return {
        "z": c.z,
        "p_value": c.p_value,
        "checks": checks,
        "passed": sum(checks.values()),
        "cases": len(checks),
        "ok": all(checks.values()),
    }


def _exp(n: int, rc: float, rt: float) -> tuple[Variant, Variant]:
    return Variant("control", n, round(n * rc)), Variant("variant", n, round(n * rt))


def decision() -> dict[str, object]:
    """Decision accuracy over labelled experiments (real effect -> expect significant; null -> not)."""
    experiments = [
        (_exp(5000, 0.10, 0.13), True),  # clear effect
        (_exp(8000, 0.20, 0.23), True),  # clear effect
        (_exp(6000, 0.05, 0.07), True),  # clear effect
        (_exp(5000, 0.10, 0.10), False),  # no effect
        (_exp(8000, 0.20, 0.20), False),  # no effect
        (_exp(6000, 0.05, 0.05), False),  # no effect
    ]
    tp = fp = fn = tn = 0
    for (control, variant), truly in experiments:
        sig = analysis.compare(control, variant).significant
        tp += sig and truly
        fp += sig and not truly
        fn += (not sig) and truly
        tn += (not sig) and not truly
    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    return {
        "experiments": len(experiments),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "ok": fp == 0 and fn == 0,
    }


def trap() -> dict[str, object]:
    cases: dict[str, bool] = {}

    # a zero-visitor variant is dropped by analyze
    comps = analysis.analyze(Variant("control", 1000, 100), [Variant("empty", 0, 0), Variant("v", 1000, 130)])
    cases["zero_visitor_dropped"] = [c.variant for c in comps] == ["v"]

    # conversions cannot exceed visitors
    try:
        Variant("bad", 10, 11)
        cases["conversions_bounded"] = False
    except ValueError:
        cases["conversions_bounded"] = True

    # identical arms -> p == 1, not significant, zero lift
    c = analysis.compare(Variant("control", 4000, 400), Variant("v", 4000, 400))
    cases["identical_not_sig"] = (not c.significant) and abs(c.abs_lift) < 1e-12 and abs(c.p_value - 1.0) < 1e-9

    # control with no visitors is an error
    try:
        analysis.analyze(Variant("control", 0, 0), [Variant("v", 100, 10)])
        cases["empty_control_errors"] = False
    except ValueError:
        cases["empty_control_errors"] = True

    # a zero control rate yields rel_lift 0 rather than dividing by zero
    c = analysis.compare(Variant("control", 1000, 0), Variant("v", 1000, 5))
    cases["zero_rate_safe"] = c.rel_lift == 0.0

    return {"cases": len(cases), "passed": sum(cases.values()), "ok": all(cases.values()), "detail": cases}


def write_bench(bench_dir: Path) -> None:
    bench_dir.mkdir(parents=True, exist_ok=True)
    exp = {
        "control": {"name": "control", "visitors": 12000, "conversions": 1200},
        "variants": [
            {"name": "blue-button", "visitors": 12000, "conversions": 1320},
            {"name": "green-button", "visitors": 12000, "conversions": 1230},
        ],
    }
    (bench_dir / "experiment.json").write_text(json.dumps(exp, indent=2) + "\n", encoding="utf-8")


def measure(bench_dir: Path | None = None) -> dict[str, object]:
    if bench_dir is not None:
        write_bench(bench_dir)
    return {
        "abtest": __version__,
        "normal": normal_vs_scipy(),
        "ztest": ztest_worked(),
        "decision": decision(),
        "trap": trap(),
    }


def headline(data: dict[str, object]) -> str:
    n, z, d, t = data["normal"], data["ztest"], data["decision"], data["trap"]
    return (
        f"normal vs scipy {'ok' if n['ok'] else 'FAIL'}; "  # type: ignore[index]
        f"z-test {z['passed']}/{z['cases']}; "  # type: ignore[index]
        f"decision P={d['precision'] * 100:.0f}% R={d['recall'] * 100:.0f}%; "  # type: ignore[index]
        f"trap {t['passed']}/{t['cases']}"  # type: ignore[index]
    )


def to_markdown(data: dict[str, object]) -> str:
    n, z, d, t = data["normal"], data["ztest"], data["decision"], data["trap"]
    return "\n".join(
        [
            "# Measurement",
            "",
            f"abtest {data['abtest']}.",
            "",
            "## Normal functions vs SciPy",
            "",
            f"The erfc-based normal CDF/SF and the Acklam inverse match SciPy to within "
            f"**{max(n['cdf_err'], n['sf_err'], n['ppf_err']):.1e}**: "  # type: ignore[index]
            f"**{'match' if n['ok'] else 'MISMATCH'}**.",  # type: ignore[index]
            "",
            "## Worked z-test",
            "",
            f"Control 10% vs variant 12.5% on 2000 users each gives z = **{z['z']:.3f}**, "  # type: ignore[index]
            f"two-sided p = **{z['p_value']:.4g}**; lift and p cross-check against SciPy "  # type: ignore[index]
            f"(**{z['passed']}/{z['cases']}** checks).",  # type: ignore[index]
            "",
            "## Decision accuracy",
            "",
            f"Over six labelled experiments (three with a real effect, three null) the significance "
            f"decision has precision **{d['precision'] * 100:.0f}%** and recall **{d['recall'] * 100:.0f}%**.",  # type: ignore[index]
            "",
            "## Regression trap",
            "",
            f"**{t['passed']}/{t['cases']}** edge cases pass: zero-visitor variant dropped, conversions "  # type: ignore[index]
            f"bounded by visitors, identical arms give p = 1, empty control errors, zero control rate "
            f"is division-safe.",
            "",
        ]
    )


def figure(data: dict[str, object], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    experiments = [
        (_exp(5000, 0.10, 0.13), "effect"),
        (_exp(8000, 0.20, 0.23), "effect"),
        (_exp(6000, 0.05, 0.07), "effect"),
        (_exp(5000, 0.10, 0.10), "null"),
        (_exp(8000, 0.20, 0.20), "null"),
        (_exp(6000, 0.05, 0.05), "null"),
    ]
    pvals = [analysis.compare(c, v).p_value for (c, v), _ in experiments]
    labels = [f"{lbl}{i}" for i, (_, lbl) in enumerate(experiments)]
    trap_detail = data["trap"]["detail"]  # type: ignore[index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    ax1.bar(range(len(pvals)), pvals, color=["#15803d" if p < 0.05 else "#b45309" for p in pvals])
    ax1.axhline(0.05, color="#b91c1c", linestyle="--", linewidth=1, label="alpha = 0.05")
    ax1.set_xticks(range(len(labels)))
    ax1.set_xticklabels(labels, fontsize=8, rotation=30)
    ax1.set_ylabel("p-value")
    ax1.set_title("Decision p-values (effect vs null)")
    ax1.legend(fontsize=8)

    keys = list(trap_detail)
    ax2.barh(
        range(len(keys)),
        [1 if trap_detail[k] else 0 for k in keys],
        color=["#15803d" if trap_detail[k] else "#b91c1c" for k in keys],
    )
    ax2.set_yticks(range(len(keys)))
    ax2.set_yticklabels(keys, fontsize=8)
    ax2.set_xlim(0, 1.1)
    ax2.set_title(f"Trap cases ({sum(trap_detail.values())}/{len(trap_detail)})")
    ax2.invert_yaxis()

    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def write(data: dict[str, object], out_dir: Path, make_figure: bool = True) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "measure.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (out_dir / "measure.md").write_text(to_markdown(data), encoding="utf-8")
    if make_figure:
        figure(data, out_dir / "measure.png")
