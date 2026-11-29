#!/usr/bin/env bash
# box -> local transfer without any external upload service.
# On the box:   base64 -w 76 /workspace/.../file.glb > /workspace/transfer/file.b64
# Then page through it with box.read_file(path, offset=N, limit=200) and append
# each page's plain text (strip the line-number prefix) into a local .b64 file.
# Finally:      bash transfer_from_box.sh local.b64 /home/sam/3d-deliverables/output/file.glb
set -euo pipefail
B64="$1"
OUT="$2"
base64 -d "$B64" > "$OUT"
sha256sum "$OUT"
