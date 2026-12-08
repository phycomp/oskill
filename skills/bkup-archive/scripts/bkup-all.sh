#!/bin/bash
# bkup-archive — 總管：打包 → 上傳 → 輪替 → 本地清理
# 用法:
#   bash bkup-all.sh                     # 立即執行完整備份（排程與手動皆用此入口）
#   bash bkup-all.sh --catch-up          # 補跑模式：距上次成功 < 27 天則跳過（供 Persistent 補跑）
#   bash bkup-all.sh --include-oauth     # 將 .config/{gws,ytauto}（此帳號 OAuth 憑證）一併備份
#   bash bkup-all.sh --dry-run           # 只顯示備份計畫（含 OAuth 憑證納入狀態），不打包不上傳
# 環境:
#   BKUP_INCLUDE_OAUTH=1                 # 同 --include-oauth（排程 timer 想納入時在 unit 加 Environment=）
#   BKUP_STAGE / KEEP_LOCAL / KEEP_REMOTE 見各腳本
# OAuth 憑證決策優先序：--include-oauth 旗標 > BKUP_INCLUDE_OAUTH 環境變數 > 互動終端詢問（預設否）
#   > 無終端（排程）時一律採預設（排除）
# 退出碼: 0=成功  1=打包/上傳失敗  2=參數錯誤  3=備份成功但輪替需人工
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAGE="${BKUP_STAGE:-$HOME/.backup-work}"
KEEP_LOCAL="${KEEP_LOCAL:-2}"

# ── 參數解析（未知參數直接拒絕 — 絕不靜默改成完整備份）──
MODE=run
FLAG_OAUTH=0
for arg in "$@"; do
  case "$arg" in
    --catch-up)      MODE=catch-up ;;
    --dry-run)       MODE=dry-run ;;
    --include-oauth) FLAG_OAUTH=1 ;;
    *) echo "未知參數：$arg — 用法：bkup-all.sh [--catch-up] [--dry-run] [--include-oauth]" >&2; exit 2 ;;
  esac
done

# ── OAuth 憑證（.config/gws、.config/ytauto）提醒與決策 ──
# 這兩個目錄是「備份目的地帳號」的活體憑證：gws 內 credentials.enc（密文）與
# .encryption_key（金鑰）同目錄存放 — 取得備份即可還原出可用憑證。預設排除；
# 僅在明確選擇時納入（遺失時重新 gws auth login -s drive / ytauto OAuth 即可重取）。
if [[ "$FLAG_OAUTH" == "1" ]]; then
  export BKUP_INCLUDE_OAUTH=1
elif [[ "${BKUP_INCLUDE_OAUTH:-}" == "1" || "${BKUP_INCLUDE_OAUTH:-}" == "0" ]]; then
  export BKUP_INCLUDE_OAUTH   # 環境變數已明示，沿用並確保匯出給子行程
elif [[ -t 0 && -t 1 ]]; then
  echo ""
  echo "⚠ 提醒：預設不會備份 .config/gws 與 .config/ytauto（此 Google 帳號的 OAuth 憑證；"
  echo "   gws 目錄內密文與解密金鑰成對存放，取得備份即可還原憑證）。"
  read -t 120 -rp "   是否將其一併備份進雲端？[y/N] " ans || ans=""
  case "$ans" in [yY]|[yY][eE][sS]) export BKUP_INCLUDE_OAUTH=1 ;; *) export BKUP_INCLUDE_OAUTH=0 ;; esac
else
  export BKUP_INCLUDE_OAUTH=0   # 排程環境（無終端）：一律預設排除
fi

# ── dry-run：顯示計畫後離開，零副作用 ──
if [[ "$MODE" == "dry-run" ]]; then
  echo "── dry-run：只顯示備份計畫，不打包、不上傳 ──"
  echo "來源：$HOME 頂層目錄（自動發現）+ .agents + dotfiles（.ssh/.credentials/.config…）"
  echo "      + /mnt/c/Users/win（Desktop/Downloads/Documents）+ postgres 一致性快照（運行中時）"
  if [[ "${BKUP_INCLUDE_OAUTH:-0}" == "1" ]]; then
    echo "OAuth 憑證（.config/gws、.config/ytauto）：納入 — 備份可還原此帳號憑證，請確認可接受"
  else
    echo "OAuth 憑證（.config/gws、.config/ytauto）：排除（--include-oauth / BKUP_INCLUDE_OAUTH=1 可納入）"
  fi
  echo "輪替：雲端保留 ${KEEP_REMOTE:-1} 份 · 本地保留 $KEEP_LOCAL 份"
  exit 0
fi

mkdir -p "$STAGE"

# flock 防重疊（排程 + 手動同時觸發時只跑一份）
exec 9>"$STAGE/bkup.lock"
flock -n 9 || { echo "已有備份程序執行中，本次跳過"; exit 0; }

TS=$(date +%Y%m%d-%H%M%S)

# ── 補跑模式：27 天內成功過就不重複備份 ──
if [[ "$MODE" == "catch-up" ]]; then
  LAST=$(cat "$STAGE/last-success.txt" 2>/dev/null | grep -o '[0-9-]*' | head -1)
  LAST=${LAST:-0}
  LAST_EPOCH=$(date -d "${LAST:0:4}-${LAST:4:2}-${LAST:6:2}" +%s 2>/dev/null || echo 0)
  AGE=$(( ( $(date +%s) - LAST_EPOCH ) / 86400 ))
  if (( AGE < 27 )); then
    echo "上次成功：$LAST（$AGE 天前），未達補跑門檻，跳過"
    exit 0
  fi
  echo "補跑模式：上次成功已 $AGE 天前，執行備份"
fi

echo "════ bkup-archive 開始：$TS ════"
bash "$HERE/bkup.sh"          "$TS" || { echo "════ 打包失敗，中止 ════"; exit 1; }
bash "$HERE/drive-upload.sh"  "$TS" || { echo "════ 上傳失敗，封存保留於 $STAGE/home-backup-$TS ════"; exit 1; }
RC=0
bash "$HERE/drive-rotate.sh"  "$TS" || RC=3

# ── 本地輪替：保留最近 KEEP_LOCAL 份（快速還原層）──
ls -1dt "$STAGE"/home-backup-* 2>/dev/null | tail -n +"$((KEEP_LOCAL + 1))" \
  | while read -r d; do rm -rf -- "$d" && echo "本地輪替刪除：$(basename "$d")"; done

if [[ "${BKUP_INCLUDE_OAUTH:-0}" == "1" ]]; then OAUTH_LABEL="OAuth 憑證已納入"; else OAUTH_LABEL="OAuth 憑證未納入（.config/{gws,ytauto}）"; fi
echo "════ bkup-archive 完成：home-backup-$TS（rc=$RC · $OAUTH_LABEL）════"
exit $RC
