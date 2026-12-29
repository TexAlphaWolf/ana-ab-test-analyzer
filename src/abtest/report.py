"""Render comparisons as text/JSON/CSV/Markdown or a standalone HTML dashboard."""

from __future__ import annotations

import csv
import html
import io
import json
from collections.abc import Iterable

from abtest.analysis import winner
from abtest.model import Comparison


def _pct(x: float) -> str:
    return f"{x * 100:.2f}%"


def render(comparisons: Iterable[Comparison], fmt: str = "text") -> str:
    comps = list(comparisons)
    win = winner(comps)
    if fmt == "json":
        return json.dumps(
            {
                "summary": {"variants": len(comps), "winner": win.variant if win else None},
                "comparisons": [c.to_dict() for c in comps],
            },
            indent=2,
        )
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(
            [
                "variant",
                "control_rate",
                "variant_rate",
                "abs_lift",
                "rel_lift",
                "z",
                "p_value",
                "ci_low",
                "ci_high",
                "significant",
            ]
        )
        for c in comps:
            w.writerow(
                [
                    c.variant,
                    f"{c.control_rate:.6f}",
                    f"{c.variant_rate:.6f}",
                    f"{c.abs_lift:.6f}",
                    f"{c.rel_lift:.6f}",
                    f"{c.z:.4f}",
                    f"{c.p_value:.6f}",
                    f"{c.ci_low:.6f}",
                    f"{c.ci_high:.6f}",
                    int(c.significant),
                ]
            )
        return buf.getvalue()
    if fmt == "markdown":
        if not comps:
            return "# A/B test\n\nNo variants.\n"
        lines = [
            "# A/B test",
            "",
            "| Variant | Rate | Lift | p-value | 95% CI | Significant |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for c in comps:
            ci = f"[{_pct(c.ci_low)}, {_pct(c.ci_high)}]"
            lines.append(
                f"| {c.variant} | {_pct(c.variant_rate)} | {_pct(c.rel_lift)} | {c.p_value:.4f} | {ci} | "
                f"{'yes' if c.significant else 'no'} |"
            )
        if win:
            lines += ["", f"**Winner:** {win.variant} ({_pct(win.rel_lift)} lift, p={win.p_value:.4f})."]
        return "\n".join(lines) + "\n"

    # text
    if not comps:
        return "no variants\n"
    out = [f"{len(comps)} variants vs control"]
    for c in comps:
        tag = "SIG" if c.significant else "ns"
        out.append(
            f"{tag:4} {c.variant:12} rate={_pct(c.variant_rate)} lift={_pct(c.rel_lift)} "
            f"p={c.p_value:.4f} CI=[{_pct(c.ci_low)},{_pct(c.ci_high)}]"
        )
    win = winner(comps)
    out.append(f"winner: {win.variant}" if win else "winner: none")
    return "\n".join(out) + "\n"


def dashboard_html(comparisons: Iterable[Comparison], control_rate: float, title: str = "A/B test") -> str:
    comps = list(comparisons)
    win = winner(comps)
    win_name = html.escape(win.variant) if win else "\u2013"
    cards = (
        f'<div class="kpi"><div class="n">{len(comps)}</div><div class="l">variants</div></div>'
        f'<div class="kpi"><div class="n">{_pct(control_rate)}</div><div class="l">control rate</div></div>'
        f'<div class="kpi"><div class="n" style="color:#15803d">{win_name}</div>'
        f'<div class="l">winner</div></div>'
    )
    rows = ""
    for c in comps:
        cls = "good" if c.significant and c.abs_lift > 0 else ("bad" if c.significant and c.abs_lift < 0 else "")
        rows += (
            f"<tr><td>{html.escape(c.variant)}</td><td>{_pct(c.variant_rate)}</td>"
            f"<td class='{cls}'>{_pct(c.rel_lift)}</td><td>{c.p_value:.4f}</td>"
            f"<td>[{_pct(c.ci_low)}, {_pct(c.ci_high)}]</td>"
            f"<td>{'yes' if c.significant else 'no'}</td></tr>"
        )
    if not rows:
        rows = "<tr><td colspan='6'>No variants.</td></tr>"
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{html.escape(title)}</title><style>"
        ":root{--bg:#fff;--fg:#111;--mut:#666;--line:#e5e7eb;--good:#15803d;--bad:#b91c1c;--card:#f8fafc}"
        "@media(prefers-color-scheme:dark){:root{--bg:#0b0e14;--fg:#e6e6e6;--mut:#9aa4b2;--line:#222a37;"
        "--good:#4ade80;--bad:#f87171;--card:#121722}}"
        "body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px}"
        "h1{font-size:20px;margin:0 0 16px}.kpis{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:20px}"
        ".kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 18px;min-width:90px}"
        ".kpi .n{font-size:24px;font-weight:700}.kpi .l{color:var(--mut);font-size:12px}"
        "table{border-collapse:collapse;width:100%;font-size:14px}"
        "th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line)}"
        "th{color:var(--mut);font-weight:600}td.good{color:var(--good);font-weight:600}td.bad{color:var(--bad);font-weight:600}"
        "</style></head><body>"
        f"<h1>{html.escape(title)}</h1>"
        f'<div class="kpis">{cards}</div>'
        "<table><thead><tr><th>Variant</th><th>Rate</th><th>Rel. lift</th><th>p-value</th>"
        "<th>95% CI (abs)</th><th>Significant</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></body></html>"
    )
