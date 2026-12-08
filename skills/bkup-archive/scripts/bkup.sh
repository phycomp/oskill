#!/bin/bash
# bkup-archive — 步驟 1/3：家目錄分類打包（本地層）
# 用法: bash bkup.sh [時間戳YYYYMMDD-HHMMSS]
# 環境: BKUP_STAGE（暫存根目錄，預設 ~/bkupUleam）
set -uo pipefail

TS="${1:-$(date +%Y%m%d-%H%M%S)}"
STAGE="${BKUP_STAGE:-$HOME/bkupUleam}"
OUT="$STAGE/home-backup-$TS"
LOG="$STAGE/logs"
mkdir -p "$OUT" "$LOG"
exec > >(tee -a "$LOG/pack-$TS.log") 2>&1

# ── 排除：可再生目錄（套件安裝物、快取）──
EXCL=(--exclude='.venv' --exclude='node_modules' --exclude='__pycache__'
      --exclude='*.pyc' --exclude='.pytest_cache' --exclude='.ruff_cache'
      --exclude='.mypy_cache' --exclude='target')

# ── postgres 一致性（必須在分類打包「之前」決定，排除旗標才會生效）──
# 運行中 → pg_dumpall 快照 + 排除活體 PGDATA；停機 → PGDATA 隨分類 tar（uid 70 由 sudo 層讀取）
PG_NOTE="postgres 停機，PGDATA 隨分類 tar 保存（sudo 層）"
PG_EXCL=()
if command -v pg_isready >/dev/null && pg_isready -q 2>/dev/null; then
  PG_EXCL=(--exclude='agent/data/postgres')
  if sudo -n -u postgres pg_dumpall 2>>"$LOG/tar-warn-$TS.log" | gzip > "$OUT/postgres-db.dump.gz"; then
    PG_NOTE="pg_dumpall 快照（postgres-db.dump.gz），活體 PGDATA 已排除"
    echo "✓ postgres-db.dump.gz（pg_dumpall 一致性快照）"
  else
    PG_NOTE="⚠ pg_dumpall 失敗且活體 PGDATA 已排除 — DB 未包含在此備份"
    echo "✗ pg_dumpall 失敗（活體 PGDATA 已排除，詳 log）"
  fi
fi
EXCL+=("${PG_EXCL[@]}")

# ── 頂層拒備清單 ──
DENY=(flex AppData Desktop Documents Downloads .backup-work bkupUleam)
is_deny() {
  local d
  for d in "${DENY[@]}"; do [[ "$1" == "$d" ]] && return 0; done
  [[ "$1" == home-backup-* ]] && return 0   # 備份輸出不得遞迴備份（防膨脹）
  return 1
}

# tar 退出碼：0=乾淨、1=警告（檔案讀取中變動）可接受、≥2=致命 → sudo 重試（uid 70 postgres 目錄）
tar_one() {
  local name="$1"; shift
  local f="$OUT/$name.tar.gz" rc
  tar czf "$f" "${EXCL[@]}" "$@" 2>>"$LOG/tar-warn-$TS.log"; rc=$?
  if (( rc <= 1 )); then
    echo "✓ $name.tar.gz  $(du -h "$f" | cut -f1)"; return 0
  fi
  echo "⚠ $name 一般打包失敗（tar exit $rc，常見於 uid70 postgres 目錄），改用 sudo"
  if sudo -n tar czf "$f.tmp" "${EXCL[@]}" "$@" 2>>"$LOG/tar-warn-$TS.log"; then
    sudo -n chown "$(id -u):$(id -g)" "$f.tmp" && mv "$f.tmp" "$f"
    echo "✓ $name.tar.gz（sudo 層）  $(du -h "$f" | cut -f1)"; return 0
  fi
  rm -f "$f.tmp"; echo "✗ $name 打包失敗"; return 1
}

cd "$HOME"
FAIL=0

# ── 1. 分類容器（自動發現頂層目錄，套用拒備清單；skill-reports 由此層打包）──
for d in */; do
  d="${d%/}"
  is_deny "$d" && continue
  tar_one "$d" "$d" || FAIL=$((FAIL+1))
done

# ── 2. agents 技能庫（隱藏目錄，*/ 不會掃到，需專屬步驟）──
[[ -d .agents ]] && { tar_one agents-skills .agents || FAIL=$((FAIL+1)); }

# ── 3. dotfiles（含 .ssh/.credentials；OAuth 憑證目錄依決策納入/排除）──
# .config/gws、.config/ytauto 是「備份目的地帳號」的活體憑證 — gws 內 credentials.enc（密文）
# 與 .encryption_key（金鑰）同目錄存放，取得備份即可還原出可用憑證。預設排除；僅當
# BKUP_INCLUDE_OAUTH=1（bkup-all.sh --include-oauth 或互動選擇）時納入
OAUTH_EXCL=(--exclude='.config/gws' --exclude='.config/ytauto')
OAUTH_NOTE="排除（預設）— 遺失時重跑 gws auth login -s drive / ytauto OAuth 即可重取"
if [[ "${BKUP_INCLUDE_OAUTH:-0}" == "1" ]]; then
  OAUTH_EXCL=()
  OAUTH_NOTE="⚠ 包含 — 目的地帳號 OAuth 憑證隨備份上傳（密文與解密金鑰成對，備份可還原）"
  echo "⚠ $OAUTH_NOTE"
fi
DF=(.bashrc .bash_profile .bash_logout .bash_aliases .bash_completions .profile
    .gitconfig .inputrc .npmrc .wget-hsts .psql_history .python_history .bash_history
    .claude_desktop_config.json .claude.json .claude .ssh .credentials .docker
    .streamlit .jupyter .ipython .hyperframes .humming .genoffice .nv .config)
DF_EXIST=()
for d in "${DF[@]}"; do [[ -e "$d" ]] && DF_EXIST+=("$d"); done
if (( ${#DF_EXIST[@]} > 0 )); then
  tar czf "$OUT/dotfiles.tar.gz" "${EXCL[@]}" "${OAUTH_EXCL[@]}" \
    --exclude='.config/ai.opencode.desktop/cli' \
    --exclude='*/Cache' --exclude='*/CacheStorage' --exclude='*/Code Cache' \
    --exclude='*/GPUCache' --exclude='*/GPUPersistentCache' --exclude='*/DawnGraphiteCache' \
    --exclude='*/DawnWebGPUCache' --exclude='*/compile-cache' \
    "${DF_EXIST[@]}" 2>>"$LOG/tar-warn-$TS.log" \
    && echo "✓ dotfiles.tar.gz  $(du -h "$OUT/dotfiles.tar.gz" | cut -f1)" \
    || { echo "✗ dotfiles 打包失敗"; FAIL=$((FAIL+1)); }
fi

# ── 4. Windows 個人檔案夾（WSL /mnt/c；非 WSL 環境自動跳過）──
WIN=/mnt/c/Users/win
if [[ -d "$WIN" ]]; then
  tar czf "$OUT/windows-personal.tar.gz" -C "$WIN" Desktop Downloads Documents \
    2>>"$LOG/tar-warn-$TS.log" \
    && echo "✓ windows-personal.tar.gz  $(du -h "$OUT/windows-personal.tar.gz" | cut -f1)" \
    || echo "⚠ windows-personal 打包警告（tar exit $?，非致命）"
fi

# ── 5. INFO + MANIFEST（sha256sum -c 相容格式：純「hash  檔名」兩欄）──
# 注意：重導向會先建立 MANIFEST.txt，glob 因此含它 — 必須明確跳過自己（否則自雜湊永遠不符）
{
  echo "# 家目錄備份 — $TS"
  echo "# 主機: $(uname -n) · 產出: $(date '+%F %T')"
  echo "# postgres: $PG_NOTE"
  echo "# OAuth 憑證（.config/gws、.config/ytauto）: $OAUTH_NOTE"
  echo "# 還原：進入本目錄後 sha256sum -c MANIFEST.txt；tar xzf <分類>.tar.gz -C /home/sam"
} > "$OUT/INFO.txt"
for f in "$OUT"/*; do
  [[ "$(basename "$f")" == "MANIFEST.txt" ]] && continue
  printf "%s  %s\n" "$(sha256sum "$f" | cut -d' ' -f1)" "$(basename "$f")"
done > "$OUT/MANIFEST.txt"

echo "──── 打包完成：$OUT（$(du -sh "$OUT" | cut -f1)，失敗 $FAIL 項）────"
[[ "${BKUP_INCLUDE_OAUTH:-0}" == "1" ]] || \
  echo "ℹ 提醒：.config/{gws,ytauto}（OAuth 憑證）未隨此備份上傳；要納入請加 --include-oauth 重跑"
(( FAIL == 0 )) || exit 1
