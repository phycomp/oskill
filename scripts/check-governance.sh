#!/usr/bin/env bash
# 技能治理一致性檢查（唯讀）。
# 用法： bash ~/oskill/scripts/check-governance.sh
# 退出碼：0 = 全部通過；1 = 有失敗項目。
set -uo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
HOME_DIR="${HOME:?HOME must be set}"
CANONICAL="$HOME_DIR/.config/skill-timer/self-developed.list"
MOUNT="$REPO_DIR/self-developed.list"
DIRS=("$HOME_DIR/.agents/skills" "$HOME_DIR/.opencode/skills" "$HOME_DIR/.claude/skills")
fail=0

ok()   { printf 'OK   %s\n' "$1"; }
bad()  { printf 'FAIL %s\n' "$1"; fail=$((fail + 1)); }
warn() { printf 'WARN %s\n' "$1"; }

echo "== 1. 清單一致性（治理清單＝可攜掛載清單）=="
if [ -f "$CANONICAL" ]; then
  if diff -q <(sort "$CANONICAL") <(sort "$MOUNT") >/dev/null; then
    ok "治理清單與掛載清單名稱一致（各 $(grep -c . "$MOUNT") 項）"
  else
    bad "清單不一致：$(comm -3 <(sort "$CANONICAL") <(sort "$MOUNT") | tr '\n' ' ')"
  fi
  if ! diff -q "$CANONICAL" "$MOUNT" >/dev/null; then
    warn "順序不同（不影響功能，但 SKILLS.md 編號以掛載清單為準）"
  fi
else
  warn "找不到 $CANONICAL（非本機環境可忽略）"
fi

echo "== 2. 掛載清單完整性 =="
dup="$(sort "$MOUNT" | uniq -d)"
[ -z "$dup" ] && ok "掛載清單無重複" || bad "掛載清單重複：$dup"
missing=""
while read -r n; do
  [ -n "$n" ] || continue
  [ -f "$REPO_DIR/skills/$n/SKILL.md" ] || missing="$missing $n"
done < "$MOUNT"
[ -z "$missing" ] && ok "每個掛載名稱都有 skills/<name>/SKILL.md" || bad "缺 SKILL.md：$missing"

echo "== 3. 索引列數 =="
rows="$(grep -cE '^\| [0-9]+ \|' "$REPO_DIR/SKILLS.md")"
want="$(grep -c . "$MOUNT")"
[ "$rows" = "$want" ] && ok "SKILLS.md 列數 $rows = 掛載筆數 $want" \
                      || bad "SKILLS.md 列數 $rows ≠ 掛載筆數 $want（重跑產生器）"

echo "== 4. symlink 指向與完整性 =="
if [ "$REPO_DIR" != "$HOME_DIR/oskill" ]; then
  warn "本 repo 不是 ~/oskill（未安裝），略過 symlink 檢查；安裝請執行 bash bootstrap.sh"
else
wrong=0
while read -r n; do
  [ -n "$n" ] || continue
  for d in "${DIRS[@]}"; do
    p="$d/$n"
    if [ -L "$p" ]; then
      case "$(readlink -f "$p")" in
        "$REPO_DIR"/skills/*) ;;
        *) wrong=$((wrong + 1)); echo "     WRONG $p -> $(readlink -f "$p")" ;;
      esac
    elif [ ! -e "$p" ]; then
      wrong=$((wrong + 1)); echo "     MISSING $p"
    fi
  done
done < "$MOUNT"
[ "$wrong" = 0 ] && ok "掛載清單在三個技能目錄皆存在且指向本 repo" || bad "$wrong 個 symlink 異常"

broken="$(find "${DIRS[@]}" -maxdepth 1 -xtype l 2>/dev/null | wc -l)"
[ "$broken" = 0 ] && ok "broken symlink = 0" || bad "broken symlink = $broken"

stale="$(find "${DIRS[@]}" -maxdepth 1 -type l -exec sh -c 'for p; do case "$(readlink -f "$p")" in */oskill-work/*) echo "$p";; esac; done' _ {} + 2>/dev/null | wc -l)"
[ "$stale" = 0 ] && ok "無殘留指向 ~/oskill-work 的 symlink" || bad "殘留指向 oskill-work：$stale 個"
fi

echo "== 5. 憑證不入庫 =="
hits="$(cd "$REPO_DIR" && git ls-files | grep -Ei '(^|/)(\.env|\.env\..*|cookies\.json|client_secret.*|id_rsa|id_ed25519|.*\.pem)$' \
  | grep -v '\.env\.example$' \
  | grep -v '/__tests__/fixtures/')"
if [ -n "$hits" ]; then
  bad "repo 追蹤了疑似憑證檔：$(echo "$hits" | tr '\n' ' ')"
else
  ok "repo 未追蹤 .env／cookies／私鑰（.env.example 與測試 fixture 已排除）"
fi

echo
[ "$fail" = 0 ] && echo "GOVERNANCE_OK failures=0" || echo "GOVERNANCE_FAIL failures=$fail"
exit $([ "$fail" = 0 ] && echo 0 || echo 1)
