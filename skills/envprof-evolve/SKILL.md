---
name: envprof-evolve
description: 將 env-profile 管線與個人技能鏈的「開發→檢視→從對話沉澱→優化」流程沉澱為可重用 SOP。use when 要優化個人技能流程、延續 env-profile 重構、跑 audit/darwin/push gate、或從 session 沉澱提案；非 router，不新增決策，不改 Q1–Q42。
version: "1.5.0"
---

# envprof-evolve — 技能流程進化 SOP

> **Entry: 由 `skill-family` 索引轉介，治理入口為 `skill-gvnor`**（2026-12-09 斷鏈修復：個人 profile／技能進化目標先經 gvnor 路由表），**本技能為 SOP 執行件**。 本技能是 `skill-family` 明確路由的 SOP child（`skill-family:SKILL.md` task→hook 與索引），不是 `evolv-router` 的 child；兩者觸發詞重疊時的邊界：`envprof-evolve` 管 env-profile 管線＋個人技能鏈的開發／檢視／沉澱／優化流程，`evolv-router` 管進化演算法目標（S0–S6／E0–E3）。依「唯一閉環方向契約」，單向 hook 為刻意設計，不新增分支。

本技能是**流程沉澱**，不是新決策、不是 router。它固化已裁決的 Q1–Q42，供後續優化技能流程時直接遵循。

## 四項不可動（任何階段都不得改）

1. 所有回覆、說明、產出文件一律使用繁體中文（正體中文）。
2. 憑證政策：token／API key／私鑰／session cookie 不落 repo、不進剖面、不進日誌；推送只用 `gh auth setup-git` 或暫存 `GIT_ASKPASS`。
3. Push 前人工確認：展示 remote、分支、diff、檔案清單、排除帳本，取得明確同意才 push。
4. Audit gate：develop/update 既有個人技能仍須跑 canonical `audit_skill.py`；REJECT 即停止。
### 鐵律 5：SSOT 同步（2026-12-09 使用者裁決）

**若 `~/.config/opencode/environment-profile.md` 已經更新（慣例層變更），必定同時更新 repo 的 `profile/portable.md`（SSOT）並 push。** 只改生成檔、不改 portable 視為未完成，不得宣稱進化完成。

- 執行序：先改 `profile/portable.md`（可攜慣例 SSOT）→ 跑 `generate-profile.sh` 重生剖面 → 比對生成檔內嵌慣例與 portable.md 一致 → 經 G7 push gate（展示 remote/branch/diff/清單）push 至 env-profile repo。
- 分類紀律：主機快照層變更（絕對路徑、版本號、套件數、憑證存在性）只留在生成檔的本機快照區，**不回寫 portable.md**；回寫前須逐項分類，混入主機值即違反可攜性。
- 驗證（唯讀）：生成檔「可攜個人慣例」內嵌段與 repo `portable.md` 逐行集合比對，差集須為 0。


## 耦合四級（判定是否可拆／可 hook）

| 層級 | 判定 | 證據 |
|---|---|---|
| independent | 可單獨使用 | 無共用契約、無上下文依賴 |
| decoupled | 可單獨使用但共用格式 | 共用 test-prompts／manifest 格式 |
| weak-coupled | 需少量上下文 | 需要父子索引或 allow-list 對帳 |
| strong-coupled | 不可單獨使用 | 共用契約＋需要上下文＋互為前置 |

三項證據逐條查：能否單獨使用、是否共用契約、是否需要上下文。


## 進化泳道入口（2026-12-09 混合架構：吸收 evolv-router）

本技能為**進化泳道的入口**（上游仍為 `skill-gvnor` 總入口裁決寫入；本節只裁決進化流程內事項）：

| 目標 | 落點 |
|---|---|
| E0 體檢/排序 | `darwin-skill`（`check --json --top`，G4） |
| E1–E3 執行/棘輪/holdout | `evolv-skill`（L1 執行件） |
| 進化規則來源（9 維 rubric、E0–E3 定義） | `darwin-skill`（SSOT，本技能不複製） |
| 技能集合重構/建鏈 | `skill-gvnor` 六階段摘要＋`skill-gvnor/references/chain-refactor-appendix.md` |
| 寫入技能位元組 | 回 `skill-gvnor` → `rev-skill` Gate 0–6 → `audit-skill` |

`evolv-router` 已降 thin alias 指向本節；舊進化觸發詞一律經本泳道，不再經第二入口。

## G0 — 範圍鎖定

- 只處理個人開發且被引用的技能；不碰生態系安裝技能。
- 不安裝技能；只 develop/update 既有個人技能。
- router 不 inline `darwin-skill` 的 E0–E3／9 維 rubric，改為單一 hook。
- `heatload`／`topic-distill`／`sci-sediment` 只作 darwin 題目來源，不擴大重構範圍。
- session 沉澱只處理明確指定的 session。

## G1 — 唯讀盤點

- repo／剖面／技能鏈／session DB 全部唯讀。session DB 用 `file:$HOME/.local/share/opencode/opencode.db?mode=ro`。
- 產出：產生器 SSOT、portable／host snapshot 邊界、router/parent 鏈、重疊觸發詞、deprecated 引用、allow-list 異常、耦合四級分類。
- 不修改任何技能目錄、不 commit、不 push、不建 automation。

## G2 — Audit baseline

- 對**所有將修改的技能**跑 `python3 $HOME/.agents/skills/audit-skill/scripts/audit_skill.py <dir> --name <name> --outdir $HOME/temp/audit-baseline`。
- 產出 report／json／`manifests/<name>.sha256`；逐條語意核對 HIGH/MEDIUM 是否為誤報（自改 AUDIT.md 文字、固定 argv CLI、router 列舉 child、禁令被誤判為安裝等）。
- 填 `VERDICT.md`；**REJECT 即停止**，CAUTION 需寫明緩解依據。
- **drift 收斂（2026-11-30）**：本機 develop 不 hook `audit-skill`（依 `dev-skill` D5 裁決，update 亦同）；上方 canonical 呼叫僅適用外部 install／publish／re-review baseline，或需 report／manifest 時。本技能的 G2 與 `dev-skill:D5` 一致，無雙重來源。

### 人／工作語意層與 session 提煉紀律（δ1，2026-11-30）

session 側寫分兩層，**不得混層**：

| 層 | 內容 | 範例 |
|---|---|---|
| 工具／路徑層 | 可直接寫入 environment-profile 的可攜慣例 | bash、nvim、UTF-8、git 身份、repo 層級設定 |
| 人／工作語意層 | 需先判斷是否可推廣的工作習慣與偏好；**不可直接寫入 profile** | schedule、喜好、task 意圖、完成 KPI |

- session 提煉**唯讀**：DB 用 `file:$HOME/.local/share/opencode/opencode.db?mode=ro`；`json.loads(data)` 取 text，排除 `data.skills[]` 注入假命中。
- 每項證據分級：`measured`（逐字引文可核）／`inferred`（推論，需標明依據）／`insufficient`（無資料，不可推測）。
- subagent 的行為不算使用者習慣；「完成」無 verifier 時是宣稱非證據。
- 人／工作語意層的結論只進 proposal md，經人工核准才由 `rev-skill` 寫入技能／profile。

## G3 — 測試集與 CHECKPOINT

- 為**目標技能**寫 `test-prompts.json`；格式 `{id,split,source,prompt,checks}`，`split` 用 dev／holdout。
- `darwin-skill/test-prompts.json` 是 darwin 自己的測試集，**不可**拿來測別的技能。
- checks 必須是可客觀驗證的檔案／清單陳述，不用「回答合理」這類主觀描述。
- 展示完整 JSON，通過 Phase 1 CHECKPOINT 後才進 Phase 2。

## G4 — E0 體檢與排序

- 只掃「個人開發且被引用」的技能：`python3 $HOME/.agents/skills/darwin-skill/scripts/darwin.py check --json --top 40 ...`，零 token。
- 呈現排序表（error／warning 數與風險理由），依 Q20／Q21 **串行**完整進化，一次一個；不並行、不跳過。

## G5 — TDD 實作

- RED → 驗證失敗 → GREEN（最小實作）→ 驗證通過 → REFACTOR → 全套測試。
- 修改 repo 版 `generate-profile.sh`（SSOT）並加 canary；已安裝版由 `install.sh` 覆寫，不手動分叉。
- 兩份 `portable.md` 用 `<WindowsUser>` placeholder；只推 portable，host snapshot 留本機。
- `repo-pull` 用 `ENV_PROFILE_REPO` ＋ fallback，不寫死單機路徑。
- router 的 inline 進化規則改為 hook `darwin-skill`；版本對照 Version Log。
- 冗餘技能搬到 `~/.agents/skills-archive` 並更新引用，不直接刪除。

## G6 — Re-audit 與驗證

- 改檔後重跑 `audit_skill.py`，比對 manifest；輸出 `fail=0`。
- 跑目標技能全套測試，不只單一檔案；任何失敗都要具名回報。
- 從 session 沉澱只產 **proposal md**；人工核准後才建立／更新技能。
- **session → proposal → 人工核准 → rev-skill（δ3）**：session 推導的变更一律先寫 proposal（`skill-reports/proposals/`），含 session id + 逐字引文 + R1–R4 合併 + 風險 + 待核准項；人工核准前**不碰 SKILL.md**。核准後由 `rev-skill` 走 Gate 0–6 套用，並在 `trace.jsonl` 寫一筆 `outcome`（gain 欄維持 null，除非 E2+E3）。
- `_repo_excluded.tsv` 補 path／size／reason／backup 四欄才 allow push；`profile-compact.md` 標 private only 並檢查可見性。

## G7 — Push gate 與 automation

1. 展示 remote／分支／diff／檔案清單／排除帳本。
2. 取得**當次明確確認**才 push 到 `github.com/phycomp/env-profile`（branch `main`）。
3. push 後 fresh clone：逐檔 md5、`git fsck`、對帳、`fail=0`。
4. 成功才建立每工作日 09:00 Asia/Taipei 的 fail-closed automation；失敗只回報，不自動覆蓋、reset 或 stash。
5. 跨平台只做乾淨環境模擬，如實標註「未在真實第二台主机驗證」。

## MetaSkill-Evolve 進化（δ2，2026-11-30）

本技能的進化政策定義在 `meta-skill/`（m = ψ/σ/α/π/ε），歷史在 `trace.jsonl`（h）。框架移植自 `vid-evolv/meta-skill/`，已改寫為 SOP 治理域；`vid-evolv` SSOT 未被修改。

- **m（meta-skill）**：`meta-skill/README.md` 定義 ψ（Analyzer／φ 標註）、σ（Retriever／inspirations）、α（Allocator／child budget K）、π（Proposer／δ 候選）、ε（Evolver／驗證與寫入）五代理，含治理域 8 個 φ tags、治理合規 U rubric 100 分、Frontier Eq.4、Guardrails、邊界。
- **h（history）**：`trace.jsonl` 記錄 bootstrap／outcome；**gain 欄恆為 null**，除非有 E2 盲評 + E3 實跑證據。
- **ψ tags（治理域）**：`ALLOWLIST_MISSING`、`NO_VERSION`、`NO_LOGIC_CHECK`、`WRONG_PARENT_ANCHOR`、`MANIFEST_AMBIGUOUS`、`G2_DRIFT`、`PROPOSAL_GATE_BYPASS`、`SESSION_UNVERIFIED`；每標籤须附可核證據。
- **U rubric（100 分）**：allow-list 10／version 10／Logic check 15／Entry 錨點 15／MANIFEST 判定 10／G2 drift 10／G6 proposal gate 15／session 證據 15；**低於 70 不得交付**，每維度须有證據欄。
- **快迴圈**：cold start（P̂ 未知）→ α K=3、η 均等；ΔU>0 才進 archive。
- **慢迴圈**：每 H=2 次迭代演化 m（五檔一起改）；H 未達不觸發，如實宣告。
- **邊界**：真實環境未驗證，**無 E2 盲評／E3 實跑則不宣稱進化增益**；可選 LLM 僅做文字候選，须 rule／人工覆核。

## 路徑契約

| 項目 | 路徑 |
|---|---|
| repo 根 | `$HOME/env-profile` |
| remote | `github.com/phycomp/env-profile`（main） |
| repo SSOT 產生器 | `generate-profile.sh` |
| 本機剖面 | `$HOME/.config/opencode/environment-profile.md` |
| allow-list SSOT | `$HOME/.config/skill-timer/self-developed.list` |
| archive | `~/.agents/skills-archive` |
| audit 腳本 | `$HOME/.agents/skills/audit-skill/scripts/audit_skill.py` |
| darwin 腳本 | `$HOME/.agents/skills/darwin-skill/scripts/darwin.py` |
| 測試題 | 本目錄 `test-prompts.json` |

> **MANIFEST（δ4，2026-11-30 修正）**：本技能目錄含衍生檔（`meta-skill/` 六檔、`trace.jsonl`、`test-prompts.json`），依 `audit-skill-chain` 建議 5 建立在目錄 `MANIFEST.sha256` 並執行正向 `sha256sum -c` + 兩向 comm 差集；#3 記「MANIFEST 已建立、兩向差集 0」，不再宣告 N/A。

## 紅旗（出現即停止）

- 直接 push、跳過 push 前確認或 fresh clone。
- 跳過 audit gate，或把 CAUTION 當 APPROVE 而不寫依據。
- 新增 router（Q41）、把 router inline 進化規則。
- 把 darwin 自己的測試集拿去測別的技能。
- 未經人工核准就依 session 建立／更新技能。
- 改動四項不可動，或把 `heatload`／`topic-distill`／`sci-sediment` 擴大進重構範圍。
- 對外動作（push、發布、社群上傳）未取得當次明確同意。

---

Logic check: 2026-11-30 (envprof-evolve 治理缺口修補 + δ1–δ4 + rename) — 比照 `~/skill-reports/audit-skill-chain-governance-20261130.md` 建議 2–5 收斂：補 version、Entry 反向錨點（指向真正 parent `skill-family`，非 `evolv-router`）、與 evolv-router 邊界、G2 drift 與 `dev-skill:D5` 對帳、allow-list 註冊；再依 MetaSkill-Evolve proposal 2026-11-30 套用 δ1（人／工作語意層 + session 提煉紀律）、δ2（MetaSkill-Evolve 進化章節）、δ3（G6 session→proposal→人工核准→rev-skill + trace）、δ4（MANIFEST 宣告由 N/A 改為已建立 + 兩向 comm）；末依 rev-skill Rename Capability 由 `envprof-evol` 更名為 `envprof-evolve`（完全移除舊名、無 alias），同步 parent `skill-family`（3 處）、`dev-skill` L91、allow-list、meta-skill 自稱與 trace branch。version 1.1.0→1.2.0（δ）→1.2.1（rename）。未改 Q1–Q42、未新增 router、未碰 env-profile repo 既有 `M profile/portable.md`、未 push／建 automation。Gate 0 explicit consent（「核准 1, 2」＋「完全移除舊名／全部同步」）；Gate 1 pre audit 14/100 LOW SAFE（4–5 AE4 誤報已 triage）；Gate 2 RED 8/8 failed；Gate 3 GREEN；Gate 5 drift verify；rename Gate 1 rename-pre 基線 + re-audit。

Logic check: 2026-12-09 (SSOT 同步鐵律沉澱) — 新增鐵律 5：environment-profile.md 慣例層更新必定同步 profile/portable.md 並經 G7 push；主機快照層不回寫。比對當下生成檔內嵌慣例與 repo portable.md 差集 0，無待同步項、未 push。

Logic check: 2026-12-09 (混合架構) — 升為進化泳道入口吸收 evolv-router 路由表；寫入裁決仍歸 skill-gvnor/rev-skill，evolv-router 同步降 alias。
