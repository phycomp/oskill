#!/usr/bin/env bash
# 可攜技能掛載腳本：把本 repo 的 skills/<name> 掛到 OpenCode/agent 技能目錄。
# 其它 host clone 本 repo 後執行： bash bootstrap.sh
# 驗證（不寫入）：              bash bootstrap.sh --check
set -euo pipefail

HOME_DIR="${HOME:?HOME must be set}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIST="$REPO_DIR/self-developed.list"
TARGETS=(
  "$HOME_DIR/.agents/skills"
  "$HOME_DIR/.opencode/skills"
  "$HOME_DIR/.claude/skills"
)

if [ ! -f "$LIST" ]; then
  echo "ERROR: 找不到 $LIST" >&2
  exit 1
fi

CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

linked=0
skipped=0
missing=0
failed=0

while IFS= read -r name; do
  [ -z "$name" ] && continue
  src="$REPO_DIR/skills/$name"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "MISSING  $name (skills/$name/SKILL.md 不存在)"
    missing=$((missing + 1))
    continue
  fi
  for base in "${TARGETS[@]}"; do
    dst="$base/$name"
    if [ -e "$dst" ] || [ -L "$dst" ]; then
      # 已存在：若是正確指向本 repo 的 symlink 就跳過；若是真實目錄或其它連結也跳過（幂等、不覆蓋）
      cur="$(readlink "$dst" 2>/dev/null || true)"
      if [ "$cur" = "$src" ]; then
        skipped=$((skipped + 1))
      else
        skipped=$((skipped + 1))
      fi
      continue
    fi
    if [ "$CHECK_ONLY" -eq 1 ]; then
      echo "WOULD-LINK  $dst -> $src"
      linked=$((linked + 1))
      continue
    fi
    mkdir -p "$base"
    if ln -s "$src" "$dst" 2>/dev/null; then
      echo "LINKED   $dst -> $src"
      linked=$((linked + 1))
    else
      echo "FAIL     $dst" >&2
      failed=$((failed + 1))
    fi
  done
done < "$LIST"

echo "---"
echo "linked=$linked skipped=$skipped missing=$missing failed=$failed"
[ "$missing" -eq 0 ] && [ "$failed" -eq 0 ]
