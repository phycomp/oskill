#!/usr/bin/env bash
# TDD-style smoke test for local-blender-3d. Run BEFORE declaring the skill deployable.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mktemp -d /tmp/opencode/3d-skill-test.XXXXXX)"
trap 'rm -rf "$OUT"' EXIT

MODEL_RES=160 MODEL_SAMPLES=8 \
  "${BLENDER_BIN:-/usr/sbin/blender}" -b --factory-startup \
  --python "$HERE/scripts/generate_model.py" -- "$OUT" >"$OUT/build.log" 2>&1

python3 "$HERE/scripts/verify_model.py" "$OUT"
grep -q 'MODEL_MANIFEST' "$OUT/build.log"
echo "SMOKE_OK $OUT"
