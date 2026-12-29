#!/usr/bin/env bash
# End to end for the abtest image: version, then analyze an experiment (read-only mount, stdout).
set -euo pipefail
IMG="${1:-abtest}"

test "$(docker run --rm "$IMG" --version)" = "abtest 1.0.0"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/exp.json" <<'JSON'
{"control":{"name":"control","visitors":10000,"conversions":1000},
 "variants":[{"name":"treatment","visitors":10000,"conversions":1150},
             {"name":"flat","visitors":10000,"conversions":1005}]}
JSON

out="$(docker run --rm -v "$tmp/exp.json:/data/exp.json:ro" "$IMG" analyze /data/exp.json -f json)"
echo "$out" | grep -q '"winner": "treatment"' || { echo "unexpected: $out"; exit 1; }

# --gate exits 0 when a variant wins; a missing file is a usage error (exit 2)
set +e
docker run --rm -v "$tmp/exp.json:/data/exp.json:ro" "$IMG" analyze /data/exp.json --gate >/dev/null
test $? -eq 0 || { echo "expected exit 0 with a winner"; exit 1; }
docker run --rm "$IMG" analyze /data/missing.json >/dev/null 2>&1
test $? -eq 2 || { echo "expected exit 2 on missing file"; exit 1; }
set -e

echo "docker e2e ok"
