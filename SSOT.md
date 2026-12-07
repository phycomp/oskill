# 本機技能治理 SSOT（單一規則來源）

生效：2026-12-07　｜　適用：本機所有自行開發技能的存放、掛載、註冊、變更與發布

本檔整合原先散落在 `AGENTS.md`、`README.md`、`skill-family`、`dev-skill` 的規則。衝突時以本檔為準；各處只保留指標，不重複定義。`env-profile` 只負責環境剖面（工具、路徑、憑證存在性），不重複技能治理規則。

## 1. 唯一更新上游

| 角色 | 路徑 | 狀態 |
|---|---|---|
| **SSOT repo** | `~/oskill`（remote `github.com/phycomp/oskill`，branch `main`） | 唯一可編輯上游 |
| 歷史副本 | `~/oskill-work`（同一 remote） | **deprecated（2026-12-07）**；唯讀追溯，不再更新、不再作為 symlink 目標 |
| 安裝面 | `~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` | 只放指向 SSOT 的 symlink |

- 任何技能內容變更只在 `~/oskill` 進行；`~/oskill-work` 若與 SSOT 不一致，以 `~/oskill` 為準。
- `toolkit-viz` 維持 active；其 `toolkit-viz.deprecated` 改名**不採納**（無替代技能，且 hard rule 6 與 symlink 依賴它）。

## 2. 註冊與索引（三層，角色不同，方向固定）

**單一清單**：判定「算不算自行開發」與「要掛哪些」是同一份名單，不再分成兩份。

| 層 | 位置 | 角色 | 規則 |
|---|---|---|---|
| 本機母本 | `~/.config/skill-timer/self-developed.list` | 判定＋每週檢查範圍＋掛載集合 | 由 `skill-timer` 擁有；新增／移出技能**先改這裡** |
| 可攜鏡像 | `~/oskill/self-developed.list` | `bootstrap.sh` 讀的清單；跨主機副本 | **必須與母本同名同序** |
| 索引 | `~/oskill/SKILLS.md` | 給人看的清單 | 由 `self-developed.list` ＋ frontmatter 產生；列數必須等於清單筆數 |

- 不再維護第二份名單，也不再有所謂「超集」例外。
- 每週檢查的實際 targets 仍由腳本自行收斂為「清單 ∩ `~/skill-reports/manifests/` ∩ 已掛載目錄」，沒有 manifest 的技能不會被檢查。
- 更名時舊名完全移除（無 alias），同步母本、鏡像、`SKILLS.md`、parent／child 索引與 `trace`（若有）。
- 機器驗證：`bash ~/oskill/scripts/check-governance.sh`（見 §5）。
- 現況：清單 56、索引 56 列、母本與鏡像一致。

## 3. 掛載（symlink）

- `bootstrap.sh` 對**可攜掛載清單**每個名稱，在三個安裝目錄建立 `~/oskill/skills/<name>` 的 symlink；冪等、已存在的真實目錄不覆蓋（會列入 skipped）。
- 驗證指令：`bash ~/oskill/scripts/check-governance.sh` → 必須 `GOVERNANCE_OK failures=0`；另以 `bash ~/oskill/bootstrap.sh --check` 確認 `linked=0 missing=0 failed=0`。
- 驗收條件：三個目錄的掛載清單項目皆為指向 `~/oskill` 的 symlink；指向 `~/oskill-work` 的 symlink = 0；broken symlink = 0。
- 跨主機：`git clone` 後執行 `bash bootstrap.sh`；本機 absolute path 不寫進可攜文件。若某名稱在該目錄已有真實目錄，bootstrap 會跳過並需人工裁決（不自動刪除）。

## 4. 變更流程（固定順序）

1. 在 `~/oskill/skills/<name>/` 編輯（技能檔變更須先套 hard rule 2 `writing-skills`）。
2. 新技能先登記：`~/.config/skill-timer/self-developed.list` → 複製為 `~/oskill/self-developed.list` → `python3 scripts/gen-skills-table.py` 更新 `SKILLS.md` → `bash bootstrap.sh` 建立三目錄 symlink。
3. 技能若有 `MANIFEST.sha256`，重跑 `sha256sum -c`，並以正向／兩向差集對帳。
4. `bash scripts/check-governance.sh`（清單／索引／symlink／憑證一次驗完）。
5. commit（scoped message）；push 前展示 remote／branch／diff／檔案清單／排除帳本，取得**當次明確同意**。
6. push 後 fresh clone：逐檔 md5、`git fsck`、對帳 `fail=0`。

## 5. 閘門

- **Audit**：develop／update 既有個人技能依 `dev-skill:D5`（本機 develop 不重複 hook）；外部 install／publish／re-review 必跑 canonical `audit_skill.py`，REJECT 即停止。
- **Push**：不得直接 push、跳過確認或 fresh clone。
- **憑證**：token／API key／私鑰／session cookie 不落 repo、不進剖面、不進日誌。
- **展示**：Streamlit 規則 SSOT 為 `~/oskill/skills/toolkit-viz/SKILL.md` §Streamlit 規則。

## 6. 目前待辦（本檔同步日）

| 項目 | 狀態 |
|---|---|
| `skills/file-distill/` 修改（SKILL.md、README.md、agents/openai.yaml） | 已檢視並補完 metadata；以 `grep CareerOS/Obsidian` 為 RED→GREEN 驗證（通過） |
| `skills/rmbkgrnd-windows/`（2026-12-07 新增，untracked） | 已登記治理清單／掛載清單／`SKILLS.md` 並掛上三目錄；仍須完成 `writing-skills` 驗證後才可提交 |
| `~/skill-reports/proposals/` 固定落點 | 未建立 |
| envprof-evolve 的 `gain` 離開 `null` | 需 E2 盲評＋E3 實跑 |
| `~/oskill-work` 實體目錄 | 已標 `DEPRECATED.md`，可擇期封存 |

### 本次整合修正（2026-12-07）

- 清單由 39 補到 56（補 16 個漏掛的：`assign-mcp`、`deploy-rakazo`、`env-profile-ops`、`file-distill`、`inspect-skill`、`push-hf`、`push-kaggle`、`push-streamlit`、`qbit-gate`、`qbit-viz`、`quant-algo-auto`、`quant-risk-bt`、`search-repo`、`skill-timer`、`viz-dboard`、`yt-vid`），並把「治理清單／掛載清單」兩份合成一份，母本與鏡像同名同序。
- `SKILLS.md` 由 39 列重生成為 56 列，頁首頁尾改為單一清單（母本＝鏡像＝索引）。
- 新增 `scripts/check-governance.sh`：把清單一致、索引列數、三個目錄 symlink、殘留 `oskill-work` 連結、憑證入庫五項變成可執行閘門。
- `bootstrap.sh` 補建 35 個缺少的 symlink（`.opencode`／`.claude` 各 16、`rmbkgrnd-windows` 三個目錄各 1），三目錄現皆為指向 `~/oskill`。
- `skills/rmbkgrnd-windows/`（第 28 項）由並行 session 於同日建立並登記；本次只補掛 symlink 與索引，未改其內容。
