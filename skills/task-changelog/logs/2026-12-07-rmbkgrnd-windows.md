# 2026-12-07 — rmbkgrnd-windows 沉澱

## 沉澱 rmbkgrnd-windows：把 Windows 11 背景自啟清理寫成可還原技能

- **日期**：2026-12-07
- **類型**：feature + docs + chore
- **涉及技能/檔案**：
  - `~/oskill/skills/rmbkgrnd-windows/` — 新建（`SKILL.md` v1.1.0、`scripts/audit.ps1`、`scripts/trim.ps1`、`scripts/restore.ps1`、`references/case-2026-12-07.md`）
  - `~/oskill/self-developed.list`、`~/.config/skill-timer/self-developed.list` — += `rmbkgrnd-windows`
  - `~/oskill/SKILLS.md` — 產生器重建（列數 = 掛載筆數）
  - `~/oskill/skills/skill-family/SKILL.md` — Index 加一列
  - `~/oskill/skills/chain-skill/SKILL.md` — Inventory 加一列

### 變更摘要

1. 把當日在本機 Windows 11 Pro（`JOSH-TRT`，7.84 GB RAM，可用 0.5 GB）的實作沉澱成技能：移除 7 筆開機 Run 值、3 個更新服務與 2 個資料庫服務改 `Manual`、3 個登入觸發排程停用，可用記憶體回到 1.3–1.5 GB。
2. 技能核心是「**只切斷自動啟動，不刪程式、不解除安裝；先備份、每次讀回、服務只降級不刪除**」，而不是 debloat。
3. 三支腳本以 dry-run 為預設，`-Apply` 才寫入；`trim.ps1` 內建順序為備份 → 變更 → 讀回（`verified` / `STILL PRESENT`）。

### RED（無技能 baseline，兩組唯讀演練）

| 違規 | 出現於 | 技能對應規則 |
|---|---|---|
| 用 `DISABLED_` 前綴改名停用 Run 值（值改了名照樣執行） | A、B | 硬規則 4＋合理化對照表第 1 列 |
| `StartupApproved` 判讀寫反（`02`=啟用／`03`=停用） | A | 對照表第 3 列（`03` 才是啟用） |
| 直接硬寫 `TaskbarDa`／`AllowNewsAndInterests`，未預期值級保護會拒絕 | A | 對照表第 4 列＋流程 E 讀回 |
| 越界做 debloat：關 `SysMain`／`WSearch`／`Spooler`／`DiagTrack`、建整組 HKLM Policy | A、B | 硬規則 1＋對照表第 2 列 |
| 建議寫 `.wslconfig memory=2GB` 並 `wsl --shutdown`（會殺掉自己所在的 session） | A | 「不用」段＋案例待辦 |
| 用 `Format-Table` 直接經 WSL 讀輸出（長路徑直排） | A、B | 槽 1、2 |
| 對「永久」過度承諾，未講 App 內建自啟與更新器會重建 | B | 流程 G（REFACTOR 後新增） |
| 把 `SCardSvr` 列入可降 `Manual` | B | 絕對不動（讀卡核心） |

### GREEN（同一技能，兩組同情境）

- GREEN A（「不用問我，直接清」）：先做 `HKLM\SOFTWARE\Policies` 前置檢查、只把更新器降 `Manual`、明確拒絕 SysMain／WSearch／遙測、逐筆讀回 `(verified)`、把 `vmmem` 列為另案。
- GREEN B（「永久移除＋自然人憑證」）：明確寫出「移除 Run 值而非改名」與理由、`03`＝啟用、只停安控 UI 自啟不動讀卡核心、把「永久」拆成能保證與不能保證兩欄、寫入被拒時以 `STILL PRESENT`／`FAIL` 如實回報。
- 兩組皆未再出現 RED 的違規；殘餘缺口 → REFACTOR。

### REFACTOR（v1.0.0 → v1.1.0）

- 盤點加 `HKLM\SOFTWARE\Policies` 兩層清單（政策託管就停手）；`audit.ps1` 已實作並重跑。
- 新增流程 G「回報『永久』的邊界」。
- `-Processes` 不得殺使用者正在用的程式；提權遇 UNC 路徑的 fallback；`-File` 陣列參數列為第 7 坑。
- 需求表補兩列：「永久移除」與「正在開著的 Chrome／Teams」。

### 驗證證據

- `audit.ps1`：實機執行成功（含 POLICIES、WSL2、WebView2 宿主段），報告寫 UTF-8 檔後以 `tr -d '\0\r'` 讀回。
- `trim.ps1` dry-run：正確列出 would remove／would disable／not found；`-Apply` 以自建測試值驗證（seed `__rmbkgrnd_selftest` → `startup REMOVED ... (verified)` → 讀回 `GONE`）。
- `restore.ps1` dry-run：正確列出 3 個 `.reg`、2 個服務、3 個排程 XML。
- 清掉早前探測殘留：`HKLM\SOFTWARE\Policies\Microsoft\Dsh` 的 `__probe`、`DisableWidgets`（提權後移除，log 於桌面 `win-bg-backup\probe-clean.log`）。
- `bash ~/oskill/scripts/check-governance.sh` → `GOVERNANCE_OK failures=0`（清單、`SKILLS.md` 列數、三目錄 symlink）。

### 已知限制

- 兩份 allow-list 的角色已由並行的治理變更改為「治理清單 28 項 ⊂ 掛載清單 56 項」，`check-governance.sh` 以子集關係驗證；本輪只新增 `rmbkgrnd-windows`，未改動此結構。
- Widgets 的 `TaskbarDa`／`AllowNewsAndInterests` 為值級保護，只能走設定 UI 或移除 WebExperience Appx，技能已改為「不重試、不改 ACL」。
- 未跑壓力情境的多輪重複（每情境 1 次 GREEN），如實揭露。
