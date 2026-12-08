#!/bin/bash
# bkup-archive — 步驟 2/3：上傳 Google Drive + 驗證
# 用法: bash drive-upload.sh <時間戳YYYYMMDD-HHMMSS>
# 環境: BKUP_STAGE；上傳成功後寫入 current-folder-id.txt 供輪替保護
set -uo pipefail

TS="${1:?需要時間戳}"
STAGE="${BKUP_STAGE:-$HOME/.backup-work}"
OUT="$STAGE/home-backup-$TS"
LOG="$STAGE/logs"
mkdir -p "$LOG"
exec > >(tee -a "$LOG/upload-$TS.log") 2>&1
export PATH="$HOME/.local/bin:$PATH"

die() { echo "✗ $*" >&2; exit 1; }

# ── 1. 認證預檢（含 headless keyring 後備：排程環境無桌面 session）──
if ! gws drive about get --params '{"fields":"user"}' >/dev/null 2>&1; then
  if GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file \
       gws drive about get --params '{"fields":"user"}' >/dev/null 2>&1; then
    export GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file
    echo "（keyring 後備：file backend）"
  else
    die "gws 認證失敗。互動環境跑 gws auth login；排程環境設 GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND=file。403 accessNotConfigured → 到 enable_url 啟用 Drive API。"
  fi
fi

# 解析 gws 輸出：跳過「Using keyring backend」前綴行，從第一個 { 開始取 JSON
gwj() { python3 -c "
import json,sys
s = sys.stdin.read(); i = s.find('{')
sys.exit(1) if i < 0 else print(json.dumps(json.loads(s[i:])))"; }

# ── 2. 配額守門：剩餘 ≥ 本次備份（上傳先行，輪替在驗證後才刪舊）──
read -r USED LIMIT < <(gws drive about get --params '{"fields":"storageQuota"}' 2>/dev/null | gwj \
  | python3 -c "import json,sys; q=json.loads(sys.stdin.read())['storageQuota']; print(q['usage'], q['limit'])")
[[ -n "${USED:-}" && -n "${LIMIT:-}" ]] || die "配額查詢失敗（gws 未回傳 storageQuota：認證或 API 狀態異常）"
NEW=$(du -sb "$OUT" | cut -f1)
FREE=$(( LIMIT - USED ))
echo "雲端：已用 $((USED/1024/1024))M / 帳號 $((LIMIT/1024/1024))M，剩 $((FREE/1024/1024))M；本次 $((NEW/1024/1024))M"
(( FREE >= NEW )) || die "雲端剩餘不足（$((FREE/1024/1024))M < $((NEW/1024/1024))M）：先清理舊 home-backup-* 或升級方案。本輪中止，遠端未變動。"

# ── 3. 建立帶時間戳資料夾（避免同日重跑撞名）──
FOLDER_ID=$(gws drive files create \
  --json "{\"name\":\"home-backup-$TS\",\"mimeType\":\"application/vnd.google-apps.folder\"}" \
  2>/dev/null | gwj | python3 -c "import json,sys; print(json.loads(sys.stdin.read())['id'])")
[[ -n "${FOLDER_ID:-}" ]] || die "建立 Drive 資料夾失敗"
echo "$FOLDER_ID" > "$STAGE/current-folder-id.txt"

# ── 4. 上傳（30/120/300s 退避重試 ×3）──
BACKOFF=(30 120 300)
upload_one() {
  local f="$1" a
  for a in 1 2 3; do
    if gws drive +upload "$f" --parent "$FOLDER_ID" >>"$LOG/gws-$TS.log" 2>&1; then
      echo "✓ $(basename "$f")"; return 0
    fi
    (( a < 3 )) && { echo "⚠ $(basename "$f") 第 $a 次失敗，${BACKOFF[$((a-1))]}s 後重試"; sleep "${BACKOFF[$((a-1))]}"; }
  done
  return 1
}
FAIL=0
cd "$OUT"
for f in *; do upload_one "$f" || { echo "✗ $f"; FAIL=$((FAIL+1)); }; done
(( FAIL == 0 )) || die "上傳失敗 $FAIL 個（資料夾 $FOLDER_ID 留存待補，本地封存於 $OUT）"

# ── 5. 驗證：名稱集合 + 位元組大小雙重比對（以父資料夾列舉，非全域檔名查詢）──
gws drive files list --params \
  "{\"q\":\"'$FOLDER_ID' in parents and trashed = false\",\"fields\":\"files(name,size)\",\"pageSize\":100}" \
  2>/dev/null | gwj > "$STAGE/drive-listing-$TS.json"
python3 - "$OUT" "$STAGE/drive-listing-$TS.json" <<'EOF'
import json, os, sys
local  = {f: os.path.getsize(os.path.join(sys.argv[1], f)) for f in os.listdir(sys.argv[1])}
remote = {f["name"]: int(f.get("size", 0)) for f in json.loads(open(sys.argv[2]).read()).get("files", [])}
miss = set(local) - set(remote)
diff = {k for k in set(local) & set(remote) if local[k] != remote[k]}
if miss or diff or len(local) != len(remote):
    print(f"✗ 驗證失敗：缺 {sorted(miss)}、大小不符 {sorted(diff)}（本地 {len(local)} / 雲端 {len(remote)}）")
    sys.exit(1)
print(f"✅ 驗證通過：{len(local)} 個檔案，名稱與位元組數一致")
EOF
[[ $? == 0 ]] || die "雲端驗證失敗（輪替未執行，遠端保有新舊兩份）"

echo "TS=$TS" > "$STAGE/last-success.txt"
echo "──── 上傳完成：home-backup-$TS（folder=$FOLDER_ID）────"
