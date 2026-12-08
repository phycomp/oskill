#!/bin/bash
# bkup-archive 自檢 — 驗證 OAuth 憑證（.config/gws、.config/ytauto）納入/排除決策與參數解析
#
# 用法:
#   bash scripts/selftest.sh            # 全部測試（t1/t2 各完整打包一次，共約 3 分鐘）
#   bash scripts/selftest.sh t3 t4 t5   # 只跑指定測試（秒級）
#
# 測試項:
#   t1  預設（未設環境變數、無旗標）→ dotfiles.tar.gz 排除 gws/ytauto，INFO.txt 記錄「排除」
#   t2  BKUP_INCLUDE_OAUTH=1          → dotfiles.tar.gz 納入 gws/ytauto（含 encryption_key），INFO.txt 記錄「包含」
#   t3  --dry-run（無 TTY）           → 顯示排除、退出碼 0、零副作用
#   t4  --dry-run --include-oauth     → 顯示納入
#   t5  未知參數                       → 退出碼 2、零副作用（絕不靜默觸發完整備份）
#   t6  BKUP_INCLUDE_OAUTH=0          → 顯示排除（環境變數明示拒絕）
#
# 警告：t1/t2 會各自完整打包到 /tmp 暫存（不上傳、不碰雲端、不影響真實 ~/.backup-work），
#       其中 t2 會把活體 OAuth 憑證打包進暫存 — 測試結束由 trap 自動銷毀。
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TMP="$(mktemp -d /tmp/bkup-selftest.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT

PASS=0 FAIL=0
ok()  { echo "  ✓ $1"; PASS=$((PASS+1)); }
bad() { echo "  ✗ $1"; FAIL=$((FAIL+1)); }

t1() {
  local S="$TMP/t1" T N
  env -u BKUP_INCLUDE_OAUTH BKUP_STAGE="$S" bash "$HERE/bkup.sh" selftest-t1 >/dev/null 2>&1
  T="$S/home-backup-selftest-t1/dotfiles.tar.gz"
  [[ -f "$T" ]] || { bad "t1 dotfiles.tar.gz 未產出"; return; }
  N=$(tar tzf "$T" | grep -cE '^\.config/(gws|ytauto)/')
  [[ "$N" -eq 0 ]] && ok "t1a 預設排除：gws/ytauto 條目數 = 0" || bad "t1a 預設排除失敗（$N 條）"
  N=$(tar tzf "$T" | grep -cE '^\.config/[a-z]')
  [[ "$N" -gt 0 ]] && ok "t1a2 .config 其餘內容仍在（$N 條）" || bad "t1a2 .config 整個消失（打包壞了）"
  grep -q 'OAuth 憑證.*排除' "$S/home-backup-selftest-t1/INFO.txt" \
    && ok "t1b INFO.txt 記錄排除狀態" || bad "t1b INFO.txt 未記錄排除狀態"
}

t2() {
  local S="$TMP/t2" T G Y
  env BKUP_INCLUDE_OAUTH=1 BKUP_STAGE="$S" bash "$HERE/bkup.sh" selftest-t2 >/dev/null 2>&1
  T="$S/home-backup-selftest-t2/dotfiles.tar.gz"
  [[ -f "$T" ]] || { bad "t2 dotfiles.tar.gz 未產出"; return; }
  G=$(tar tzf "$T" | grep -cE '^\.config/gws/')
  Y=$(tar tzf "$T" | grep -cE '^\.config/ytauto/')
  [[ "$G" -gt 0 ]] && ok "t2a BKUP_INCLUDE_OAUTH=1 → 納入 .config/gws（$G 條）" || bad "t2a 未納入 gws"
  [[ "$Y" -gt 0 ]] && ok "t2b BKUP_INCLUDE_OAUTH=1 → 納入 .config/ytauto（$Y 條）" || bad "t2b 未納入 ytauto"
  # 注意：用 grep -c（讀完整輸入）而非 grep -q — 後者提早關閉管線會讓 tar 收 SIGPIPE，
  # 在 set -o pipefail 下整條管線誤判為失敗
  N=$(tar tzf "$T" | grep -cF '.config/gws/.encryption_key')
  [[ "$N" -ge 1 ]] && ok "t2c 含 .encryption_key（密文+金鑰成對 — 安全警告屬實）" || bad "t2c 缺 .encryption_key"
  grep -q 'OAuth 憑證.*包含' "$S/home-backup-selftest-t2/INFO.txt" \
    && ok "t2d INFO.txt 記錄包含狀態" || bad "t2d INFO.txt 未記錄包含狀態"
}

t3() {
  local S="$TMP/t3" OUT RC
  OUT=$(env -u BKUP_INCLUDE_OAUTH BKUP_STAGE="$S" bash "$HERE/bkup-all.sh" --dry-run </dev/null 2>&1); RC=$?
  [[ "$RC" -eq 0 ]] && ok "t3 dry-run 退出碼 0" || bad "t3 dry-run rc=$RC"
  echo "$OUT" | grep -q '：排除' && ok "t3a dry-run 顯示 OAuth 排除" || bad "t3a dry-run 未顯示排除"
  [[ ! -d "$S" ]] && ok "t3b dry-run 零副作用（stage 未建立）" || bad "t3b dry-run 竟建立了 stage"
}

t4() {
  local OUT
  OUT=$(env -u BKUP_INCLUDE_OAUTH bash "$HERE/bkup-all.sh" --dry-run --include-oauth </dev/null 2>&1)
  echo "$OUT" | grep -q '：納入' && ok "t4 --include-oauth → 顯示納入" || bad "t4 --include-oauth 未生效"
}

t5() {
  local S="$TMP/t5" OUT RC
  OUT=$(env -u BKUP_INCLUDE_OAUTH BKUP_STAGE="$S" bash "$HERE/bkup-all.sh" --bogus-flag </dev/null 2>&1); RC=$?
  [[ "$RC" -eq 2 ]] && ok "t5 未知參數退出碼 2（拒絕執行）" || bad "t5 未知參數 rc=$RC — 未拒絕，危險！"
  [[ ! -d "$S" ]] && ok "t5b 未知參數零副作用" || bad "t5b 未知參數竟有副作用"
}

t6() {
  local OUT
  OUT=$(env BKUP_INCLUDE_OAUTH=0 bash "$HERE/bkup-all.sh" --dry-run </dev/null 2>&1)
  echo "$OUT" | grep -q '：排除' && ok "t6 BKUP_INCLUDE_OAUTH=0 → 排除" || bad "t6 env=0 未顯示排除"
}

TESTS=("$@")
[[ $# -eq 0 ]] && TESTS=(t1 t2 t3 t4 t5 t6)
for t in "${TESTS[@]}"; do
  echo "── $t ──"
  "$t"
done
echo "──── selftest 結果：PASS=$PASS FAIL=$FAIL ────"
(( FAIL == 0 ))
