#!/usr/bin/env bash
# Run this INSIDE the box shell (via box.shell). Native systemd user service, no Docker.
set -euo pipefail
BASE=/workspace/3d-native
UNIT="$HOME/.config/systemd/user/self-hosted-3d.service"
mkdir -p "$BASE/scripts" "$BASE/jobs" "$(dirname "$UNIT")"

# The two Python files must be placed here first with box.write_file:
#   /workspace/3d-native/scripts/box_service.py
#   /workspace/3d-native/scripts/generate_model.py
test -f "$BASE/scripts/box_service.py"
test -f "$BASE/scripts/generate_model.py"

cat > "$UNIT" <<EOF
[Unit]
Description=Self-hosted Blender 3D service (no external APIs)
After=network.target

[Service]
Type=simple
WorkingDirectory=$BASE
Environment=THREE_D_ROOT=$BASE
Environment=THREE_D_BIND=127.0.0.1
Environment=THREE_D_PORT=8765
ExecStart=/usr/bin/python3 $BASE/scripts/box_service.py
Restart=always

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now self-hosted-3d.service
systemctl --user --no-pager status self-hosted-3d.service | head -12
curl -fsS http://127.0.0.1:8765/health
