#!/usr/bin/env bash
# Inside the lab: Monte-Carlo the shipping test. Under A/A the rejection rate must be near alpha;
# under A/B with a real effect it must have power. Seeds are fixed, so the result is reproducible.
set -euo pipefail

RUN="${RUN:-run1}"
OUT="/out/${RUN}"
mkdir -p "$OUT"

echo "== run the Monte-Carlo (3000 A/A and 3000 A/B experiments) =="
abtest simulate --trials 3000 --n 6000 --rate 0.1 --effect 0.02 --alpha 0.05 --seed 20 | tee "$OUT/sim.json"

echo "== assert false-positive rate ~ alpha and power is high =="
python3 - "$OUT/sim.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
fpr = d["aa"]["false_positive_rate"]
power = d["ab"]["power"]
assert 0.035 <= fpr <= 0.070, f"FPR {fpr} not near alpha 0.05"
assert power >= 0.85, f"power {power} too low"
print(f"validity ok: false-positive rate {fpr:.3f} (alpha 0.05), power {power:.3f}")
PY
echo "== wrote $OUT =="
