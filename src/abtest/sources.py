"""Load an experiment (control + variants) from JSON or CSV."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from abtest.model import Variant


def _variant(row: dict[str, object]) -> Variant:
    try:
        return Variant(
            name=str(row["name"]),
            visitors=int(str(row["visitors"])),
            conversions=int(str(row["conversions"])),
        )
    except KeyError as exc:
        raise ValueError(f"variant missing field: {exc}") from exc


def load(path: str | Path) -> tuple[Variant, list[Variant]]:
    """Return (control, variants).

    JSON: ``{"control": {...}, "variants": [{...}, ...]}`` with ``name/visitors/conversions``.
    CSV: a ``name,visitors,conversions`` header; the row named ``control`` (or the first row) is the
    control, the rest are variants.
    """
    path = Path(path)
    if path.suffix.lower() == ".csv":
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        variants = [_variant(r) for r in rows]
        control = next((v for v in variants if v.name.lower() == "control"), variants[0])
        rest = [v for v in variants if v is not control]
        return control, rest
    doc = json.loads(path.read_text(encoding="utf-8"))
    return _variant(doc["control"]), [_variant(v) for v in doc.get("variants", [])]
