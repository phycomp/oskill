#!/bin/bash
# bkup-archive — 步驟 3/3：雲端輪替（僅刪 home-backup-* 模式，保留最新 KEEP_REMOTE 份）
# 用法: bash drive-rotate.sh <現行時間戳YYYYMMDD-HHMMSS 或 YYYYMMDD>
# 安全規則：
#   1. 只刪名稱完全符合 ^home-backup-[0-9]{8}(-[0-9]{6})?$ 的「資料夾」
#   2. 現行資料夾以 current-folder-id.txt 的 ID 識別，絕不刪（同名也不誤刪）
#   3. 刪除順序：資料夾內檔案逐一刪 → 刪空資料夾（files.delete 為永久刪除、釋放配額）
set -uo pipefail

CURRENT_TS="${1:?需要現行時間戳}"
KEEP="${KEEP_REMOTE:-1}"
STAGE="${BKUP_STAGE:-$HOME/.backup-work}"
LOG="$STAGE/logs"; mkdir -p "$LOG"
exec > >(tee -a "$LOG/rotate-$CURRENT_TS.log") 2>&1
export PATH="$HOME/.local/bin:$PATH"

die() { echo "✗ $*" >&2; exit 1; }

# 認證（與 drive-upload.sh 同後備邏輯）
if ! gws drive files list --params '{"pageSize":1}' >/dev/null 2>&1; then
  GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file \
    gws drive files list --params '{"pageSize":1}' >/dev/null 2>&1 \
    && export GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file \
    || die "gws 認證失敗（同 drive-upload.sh 排查）"
fi
gwj() { python3 -c "
import json,sys
s = sys.stdin.read(); i = s.find('{')
sys.exit(1) if i < 0 else print(json.dumps(json.loads(s[i:])))"; }

CURRENT_ID=$(cat "$STAGE/current-folder-id.txt" 2>/dev/null || true)

# ── 1. 列舉根層所有符合模式的備份資料夾 ──
gws drive files list --params \
  "{\"q\":\"'root' in parents and mimeType = 'application/vnd.google-apps.folder' and trashed = false\",\"fields\":\"files(id,name)\",\"pageSize\":200}" \
  2>/dev/null | gwj | python3 -c "
import json, re, sys
for f in json.loads(sys.stdin.read()).get('files', []):
    if re.fullmatch(r'home-backup-[0-9]{8}(-[0-9]{6})?', f.get('name','')):
        print(f['id'], f['name'])" > "$STAGE/rotate-candidates-$CURRENT_TS.txt"

TOTAL=$(wc -l < "$STAGE/rotate-candidates-$CURRENT_TS.txt")
echo "符合模式的備份資料夾共 $TOTAL 個（保留 $KEEP，現行 $CURRENT_ID）"
(( TOTAL > KEEP )) || { echo "無需輪替"; exit 0; }

# ── 2. 依名稱降冪排序（時間戳字典序=時間序），保留前 KEEP 份與現行 ID ──
mapfile -t VICTIMS < <(sort -k2 -r "$STAGE/rotate-candidates-$CURRENT_TS.txt" \
  | awk -v keep="$KEEP" -v cur="$CURRENT_ID" 'NR>keep && $1!=cur')

(( ${#VICTIMS[@]} > 0 )) || { echo "無需輪替（現行已在保留名單）"; exit 0; }

# ── 3. 逐資料夾刪除（先內部檔案後資料夾）──
ALERT=0
for line in "${VICTIMS[@]}"; do
  ID=${line%% *}; NAME=${line#* }
  echo "刪除舊備份：$NAME（$ID）"
  # 刪內部檔案
  gws drive files list --params \
    "{\"q\":\"'$ID' in parents and trashed = false\",\"fields\":\"files(id,name)\",\"pageSize\":100}" \
    2>/dev/null | gwj | python3 -c "
import json,sys
for f in json.loads(sys.stdin.read()).get('files',[]): print(f['id'])" \
    | while read -r fid; do
        [[ -n "$fid" ]] && gws drive files delete --params "{\"fileId\":\"$fid\"}" >>"$LOG/gws-$CURRENT_TS.log" 2>&1 \
          || { echo "  ✗ 檔案刪除失敗 $fid"; exit 1; }
      done || { echo "✗ $NAME 內部檔案刪除不完整"; ALERT=1; continue; }
  # 刪資料夾本身
  if gws drive files delete --params "{\"fileId\":\"$ID\"}" >>"$LOG/gws-$CURRENT_TS.log" 2>&1; then
    echo "  ✓ 已刪除 $NAME"
  else
    echo "  ✗ 資料夾刪除失敗 $NAME（id=$ID）"; ALERT=1
  fi
done

if (( ALERT == 1 )); then
  echo "⚠ 輪替未完全成功：備份本身已上傳驗證，請手動清理殘留（Drive 搜尋 home-backup-）"
  exit 3
fi
echo "──── 輪替完成：雲端保留 $KEEP 份 ────"
