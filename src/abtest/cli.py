"""The ``abtest`` command line."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from abtest import __version__, analysis, report, sources


def _emit(text: str, out: str | None) -> None:
    if out:
        Path(out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def cmd_analyze(args: argparse.Namespace) -> int:
    try:
        control, variants = sources.load(args.data)
    except FileNotFoundError:
        sys.stderr.write(f"no such file: {args.data}\n")
        return 2
    comps = analysis.analyze(control, variants, alpha=args.alpha, conf=args.conf)
    _emit(report.render(comps, args.format), args.out)
    if args.gate and analysis.winner(comps) is None:
        return 1
    return 0


def cmd_dashboard(args: argparse.Namespace) -> int:
    try:
        control, variants = sources.load(args.data)
    except FileNotFoundError:
        sys.stderr.write(f"no such file: {args.data}\n")
        return 2
    comps = analysis.analyze(control, variants, alpha=args.alpha, conf=args.conf)
    Path(args.out).write_text(report.dashboard_html(comps, control.rate, title=args.title), encoding="utf-8")
    sys.stdout.write(f"wrote {args.out}\n")
    return 0


def cmd_simulate(args: argparse.Namespace) -> int:
    from abtest import sim

    aa = sim.simulate_aa(trials=args.trials, n=args.n, rate=args.rate, alpha=args.alpha, seed=args.seed)
    ab = sim.simulate_ab(
        trials=args.trials, n=args.n, rate=args.rate, effect=args.effect, alpha=args.alpha, seed=args.seed + 1
    )
    sys.stdout.write(json.dumps({"aa": aa, "ab": ab}, indent=2) + "\n")
    return 0


def cmd_measure(args: argparse.Namespace) -> int:
    from abtest import measure

    data = measure.measure(Path(args.bench))
    measure.write(data, Path(args.out), make_figure=not args.no_figure)
    sys.stdout.write(measure.headline(data) + "\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="abtest", description="Analyze A/B conversion experiments.")
    p.add_argument("--version", action="version", version=f"abtest {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", help="analyze an experiment (JSON or CSV)")
    a.add_argument("data")
    a.add_argument("--alpha", type=float, default=0.05)
    a.add_argument("--conf", type=float, default=0.95)
    a.add_argument("-f", "--format", choices=["text", "json", "csv", "markdown"], default="text")
    a.add_argument("-o", "--out")
    a.add_argument("--gate", action="store_true", help="exit 1 if no variant significantly beats control")
    a.set_defaults(func=cmd_analyze)

    d = sub.add_parser("dashboard", help="write an HTML dashboard")
    d.add_argument("data")
    d.add_argument("--alpha", type=float, default=0.05)
    d.add_argument("--conf", type=float, default=0.95)
    d.add_argument("-o", "--out", required=True)
    d.add_argument("--title", default="A/B test")
    d.set_defaults(func=cmd_dashboard)

    s = sub.add_parser("simulate", help="Monte-Carlo false-positive rate and power (needs the measure extra)")
    s.add_argument("--trials", type=int, default=2000)
    s.add_argument("--n", type=int, default=5000)
    s.add_argument("--rate", type=float, default=0.1)
    s.add_argument("--effect", type=float, default=0.02)
    s.add_argument("--alpha", type=float, default=0.05)
    s.add_argument("--seed", type=int, default=7)
    s.set_defaults(func=cmd_simulate)

    m = sub.add_parser("measure", help="run the reproducible measurement")
    m.add_argument("--bench", default="bench")
    m.add_argument("--out", default="docs/results")
    m.add_argument("--no-figure", action="store_true")
    m.set_defaults(func=cmd_measure)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
