#!/usr/bin/env bash
# TDD-style smoke test for local-blender-3d. Run BEFORE declaring the skill deployable.
#
# Covers the full production line, fail-closed:
#   1. legacy single-model path (regression, unchanged invocation)
#   2. modular asset generation: 6 core modules required by the block layout
#   3. module QA gates (VERIFY_OK 6 modules)
#   4. block assembly with module GLB hash verification
#   5. combined QA gates with --modules-dir cross-check (VERIFY_OK 7 modules)
#   6. index.json accumulation (6 modules + 1 block)
#   7. negative test: tampered block module_sha256 must be rejected (B4)
#
# No network, no external 3D API, no writes outside the temp dir.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BLENDER="${BLENDER_BIN:-/usr/sbin/blender}"
export BLENDER_BIN="$BLENDER"
OUT="$(mktemp -d /tmp/opencode/3d-skill-test.XXXXXX)"
DIST="$OUT/dist"
LAST_LOG="$OUT/legacy-build.log"

on_exit() {
  local rc=$?
  if [ "$rc" -ne 0 ] && [ -f "$LAST_LOG" ]; then
    echo "SMOKE_FAIL rc=$rc ; tail of $LAST_LOG:" >&2
    tail -40 "$LAST_LOG" >&2
  fi
  rm -rf "$OUT"
}
trap on_exit EXIT

# Legacy path keeps its original resolution; modular path uses a lighter render.
MODEL_RES=160 MODEL_SAMPLES=8 \
  "$BLENDER" -b --factory-startup \
  --python "$HERE/scripts/generate_model.py" -- "$OUT" >"$LAST_LOG" 2>&1

python3 "$HERE/scripts/verify_model.py" "$OUT"
grep -q 'MODEL_MANIFEST' "$LAST_LOG"
echo "SMOKE_STAGE legacy OK"

# --- modular path: only the 6 module ids referenced by the minimal block layout ---
export MODEL_RES="${MODEL_RES:-128}"
export MODEL_SAMPLES="${MODEL_SAMPLES:-4}"
mkdir -p "$DIST"

gen_module() {
  local scope="$1" id="$2"
  LAST_LOG="$OUT/gen-$id.log"
  "$BLENDER" -b --factory-startup --python-exit-code 1 \
    --python "$HERE/scripts/generate_modular_assets.py" -- \
    --out "$DIST" --scope "$scope" --only "$id" >"$LAST_LOG" 2>&1
  grep -q "GENERATED $id " "$LAST_LOG"
}

gen_module house house_floor_tile_wood_400x400x10
gen_module house house_wall_solid_400x20x280
gen_module house house_wall_door_opening_400x20x280
gen_module house house_roof_gable_400x400x180
gen_module env   env_road_straight_400x800x10
gen_module env   env_vegetation_tree_small_200x200x400
echo "SMOKE_STAGE modules generated (6)"

LAST_LOG="$OUT/qa-modules.log"
python3 "$HERE/scripts/verify_modular_assets.py" --dir "$DIST" \
  --report "$OUT/qa-modules.json" >"$LAST_LOG" 2>&1
grep -q 'VERIFY_OK 6 modules' "$LAST_LOG"
echo "SMOKE_STAGE module gates OK"

# --- block assembly: assembler itself rejects any module GLB hash drift ---
LAST_LOG="$OUT/assemble.log"
"$BLENDER" -b --factory-startup --python-exit-code 1 \
  --python "$HERE/scripts/assemble_block.py" -- \
  --layout "$HERE/blocks/block_residential_4x4.layout.json" \
  --modules "$DIST" --out "$DIST" >"$LAST_LOG" 2>&1
grep -q '^ASSEMBLED block_residential_4x4 ' "$LAST_LOG"
grep -q '^BLOCK block_residential_4x4 ' "$LAST_LOG"
echo "SMOKE_STAGE block assembled"

LAST_LOG="$OUT/qa-all.log"
python3 "$HERE/scripts/verify_modular_assets.py" --dir "$DIST" \
  --modules-dir "$DIST" --report "$OUT/qa-all.json" >"$LAST_LOG" 2>&1
grep -q 'VERIFY_OK 7 modules' "$LAST_LOG"

python3 - "$DIST/manifests/index.json" <<'PY'
import json, sys
idx = json.load(open(sys.argv[1], encoding="utf-8"))
assert idx["schema_version"] == "modular-index/1", idx
assert idx["count"] == len(idx["modules"]) == 7, idx
ids = [m["id"] for m in idx["modules"]]
assert len(ids) == len(set(ids)), ids
assert "block_residential_4x4" in ids, ids
PY
echo "SMOKE_STAGE combined gates + index OK"

# --- negative test: a tampered block manifest hash must fail closed ---
NEG="$OUT/neg"
cp -a "$DIST" "$NEG"
python3 - "$NEG/blocks/block_residential_4x4/block_residential_4x4.manifest.json" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p, encoding="utf-8"))
d["instances"][0]["module_sha256"] = "0" * 64
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
PY

set +e
python3 "$HERE/scripts/verify_modular_assets.py" --dir "$NEG" \
  --modules-dir "$NEG" --report "$NEG/qa.json" >"$OUT/neg.log" 2>&1
neg_rc=$?
set -e
if [ "$neg_rc" -eq 0 ]; then
  echo "SMOKE_FAIL: tampered block manifest unexpectedly passed" >&2
  exit 1
fi
grep -q 'VERIFY_FAIL.*B4 module_sha256 mismatch' "$OUT/neg.log"
echo "SMOKE_STAGE fail-closed OK"

echo "SMOKE_OK $OUT (legacy + modular + block + fail-closed)"
