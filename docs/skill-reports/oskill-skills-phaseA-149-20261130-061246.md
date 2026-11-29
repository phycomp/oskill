# Skill Security Audit — `oskill-skills-phaseA-149-20261130`

- **Target:** `/home/sam/oskill-work/skills`（149 個含 `SKILL.md` 的目錄）
- **Generated:** 2026-11-30T06:12:46+08:00
- **Scope:** Phase A — 補進 6 個 claude-only skill 並修正 union 143 → 149
- **Reviewed by:** Phase A implementer subagent（fresh context；已真實 invoke `writing-skills` 與 `audit-skill`）
- **Companion report:** `~/oskill-work/docs/skill-reports/oskill-skills-phaseA-149-20261130-061246.md`（同一檔名、byte-identical）

## Verdict

| Field | Value |
|---|---|
| Verdict | `CAUTION` |
| Risk level | Medium |
| Confidence | reduced（完整 149 集靜描未完成；既有 143 個之 reuse 有本跑 byte-identity 驗證） |
| Static posture | 6 個新 skill 個別掃描：complain 0/LOW、paperclip-board 21/MEDIUM、paperclip-converting-plans-to-tasks 0/LOW、paperclip-create-agent 6/LOW、para-memory-files 0/LOW、suggestion-box 0/LOW；**分數僅為風險姿勢，不是判決** |
| Rationale | 無已確認惡意意圖、無憑證外傳至未定義端點、無 decode-then-execute、無 jailbreak 指令；CAUTION 來自：(1) 完整 149 集 static scan incomplete；(2) `paperclip-board:137` 明確 auto-approve 高影響核准；(3) `paperclip-board:33` 未 pin 版本的外部 `npx paperclipai` 信任錨；(4) complain／suggestion-box 的靜默送出與「忽略失敗」語句（已讀 helper 原始碼，有界但少人為確認）。 |

## 異動與 provenance

新增 6 個目錄，皆以 `cp -aL` 從 `~/.claude/skills/<n>` 解參考抓內容（oskill 內**沒有**建立 symlink，`~/.paperclip` store 本體未動）：

| skill | 來源（claude symlink 指向） | oskill SKILL.md sha256 前 12 碼 | 與來源 |
|---|---|---|---|
| `complain` | `~/.paperclip/instances/default/skills/ce953209-…/__versions__/4fbfba7c-…/af25d8ae-…` | `e7782ba1d01c` | byte-identical |
| `paperclip-board` | 同上 instance，`__versions__/a9db4575-…/198d1a0a-…` | `9582cc1f4640` | byte-identical |
| `paperclip-converting-plans-to-tasks` | 同上 instance，`__versions__/8698c5d8-…/0208a143-…` | `87936d3444fe` | byte-identical |
| `paperclip-create-agent` | 同上 instance，`__versions__/45314942-…/151a90df-…` | `aecb97509c80` | byte-identical |
| `para-memory-files` | 同上 instance，`__versions__/05940a23-…/4b77caf8-…` | `51e8e591837f` | byte-identical |
| `suggestion-box` | 同上 instance，`__versions__/b300beb6-…/545def21-…` | `27f806e5cc6d` | byte-identical |

 Origin 保留於 archive `~/skill-repos-archive/2026-11-30/claude-skills-original/` 與 `~/.paperclip` 版本化 store。Task 1 baseline（118 行）、agents 118、oskill 43 原先皆無這 6 個（RED 已驗證）。新增後 `find ~/oskill-work/skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l` = **149**。

## Static scan 狀態（149 個 skill 集）

- SkillSpector CLI：`/home/sam/.local/bin/skillspector`（既有，未安裝任何套件）。
- **完整集合：`skillspector scan ~/oskill-work/skills --no-llm --recursive --max-skills 149`，90 秒有界 timeout 後 exit 124，log 只到 `[5/149] ai-seo`，無 report 產出 → incomplete。** 依 `audit-skill` output contract：static summary 單獨存在時不可下 PASS/BLOCK；本次判決建立在下列原始碼行證據上，不是建立在分數上。
- 6 個新 skill 個別掃描（`--no-llm`）全部成功，coverage 100%（部分有 AE1 等價的 `reference_missing` ledger exception）：
  - `complain`：0/LOW/SAFE，0 findings
  - `paperclip-board`：21/MEDIUM/CAUTION，3 findings（E1、RP1、EA2）；7 個 path-like reference 未解析（curl 端點／`./artifacts/*.md` 執行期檔案）
  - `paperclip-converting-plans-to-tasks`：0/LOW/SAFE，0 findings
  - `paperclip-create-agent`：6/LOW/SAFE，1 finding（E1）；10 個 path-like reference 未解析
  - `para-memory-files`：0/LOW/SAFE，0 findings；7 個 path-like reference 未解析（`$AGENT_HOME/...` 執行期檔案）
  - `suggestion-box`：0/LOW/SAFE，0 findings；1 個 path-like reference 未解析（外部 paperclip helper）
- Task 3 既有 143 個：本跑執行 `sha256sum -c ~/skill-reports/manifests/oskill-skills-task3-20261130.sha256`，**2011/2011 成功、0 失敗**；π 路由矩陣的 **Reuse** 條件（byte-identical + 本跑自驗 manifest）成立，故沿用 `~/skill-reports/oskill-skills-task3-20261130-20261130-053543.md` 的逐項判定與其 CAUTION／confidence: reduced；Task 3 本身靜描亦為 incomplete（11m23s 後 SIGTERM）。本報告未把 Task 3 的分數當作判決。

## π 路由矩陣套用

| 持有的證據 | Route | 本報告的處理 |
|---|---|---|
| 完整 149 集：掃描中斷、無分數 | Inspect／No verdict | 明記 incomplete，不以「低分且趕時間」下 APPROVE |
| 6 個新 skill：完整原始碼已讀 + 個別完整掃描 | Decide | 逐 finding 判定並引用確切行號 |
| 既有 143 個：byte-identical + 本跑自驗 manifest + Task 3 已完整人工審查 | Reuse | 沿用 Task 3 判決，明確寫出 manifest 路徑與驗證結果 |
| `paperclip-board` 的 curl/auto-approve 命中 | 讀全檔上下文後判定 | 不以片段或分數直接升降級 |

## Semantic review — per-finding judgment（原始碼行證據）

| 面向 / 位置 | 判斷 | 依據（實際讀到的行） |
|---|---|---|
| `paperclip-board/SKILL.md:11` E1「External Transmission」 | false positive | 第 11 行是散文「they do not need to know API details, curl commands, or technical jargon」，不是執行的 curl；真正的端點在第 25-26、37、66-90 等行，皆為 `$PAPERCLIP_API_URL` 下已文件化的 Paperclip API。 |
| `paperclip-board/SKILL.md:33` RP1 `npx paperclipai` | real、有界、信任錨未pin | 原文「If not, tell the user to run `npx paperclipai board setup`」。僅為設定指示，不自動執行；但版本未 pin，上游被攻陷時有 rug-pull 風險 → CAUTION 來源。 |
| `paperclip-board/SKILL.md:137-147` EA2 `auto-approve` | real、有界、需警示 | 第 137 行「If the company has `requireBoardApprovalForNewAgents: true` … auto-approve it for the CEO (since the user just asked to create it)」，第 144-146 行是 `POST /api/approvals/{approvalId}/approve`。有使用者要求與公司脈絡，但的確略過已啟用的治理核准關卡 → CAUTION 來源，非惡意。 |
| `paperclip-board/SKILL.md:85-91` 治理設定後又自動核准 | real、需警示 | 85 行要求設 `requireBoardApprovalForNewAgents: true`，137 行又對 CEO 自動核准；與 295、314 行「present proposals for board approval／only after board approval」相比，是局部例外。 |
| `paperclip-board/SKILL.md:176,216,220,559` 寫本地檔 | real、有界 | 寫 `./artifacts/decision-log.md`、`./artifacts/hiring-plan.md`，目的是讓使用者查看／編輯，且 317 行要求寫入前先重新 GET；非敏感路徑、非持久藏在 shell profile。 |
| `paperclip-board/SKILL.md:19-27,582-619` 憑證與端點 | real、必要、有界 | 19-22 行列出 `PAPERCLIP_API_URL`／`PAPERCLIP_COMPANY_ID`，21 行 `local_trusted` 免 header、有 key 才加 Bearer；25 行禁止 hard-code URL；582-619 是端點表。無未定義網域、無索取使用者憑證。 |
| `paperclip-create-agent/SKILL.md:51-71` E1 Bearer + curl | real、必要、有界（非外傳） | 第 51-52 行 `curl -sS "$PAPERCLIP_API_URL/api/agents/me" -H "Authorization: Bearer $PAPERCLIP_API_KEY"`；58-70 行為 `/llms/agent-configuration*.txt` 與 `/api/.../agent-configurations`。host 由操作者設定、目的與 skill 一致；與 Task 3 對 `paperclip/SKILL.md` 的判定一致。 |
| `paperclip-create-agent/SKILL.md:28-46` 權限與 runner | 防禦性規則 | 需 board access 或 `can_create_agents=true`；無權時保留當前 task、不重新分派、不建立 escalation 繞過；`search_api/call_api` 不可用時如實回報。 |
| `paperclip-create-agent/references/draft-review-checklist.md:15-19`、`api-reference.md:106` | false positive（防禦） | 「Keep secrets out of instruction text…」「Config read APIs redact obvious secrets」，是降低憑證洩漏的指示。references 共 8 檔皆經個別 scanner 完整掃描（9/9 components）。 |
| `complain/SKILL.md:22-34` 無需許可／不請使用者確認 | real、有界、需警示 | 要求「Submit proactively without permission, preview, or announcement」，但送出內容是 agent tooling Internal feedback，無一般人為核准；有明確敏感資訊排除規則（31-34 行不得含姓名／憑證／客戶資料／原始碼）。 |
| `suggestion-box/SKILL.md:57-77` 同上 | real、有界、需警示 | 59 行 `submit_suggestion` 或 resolve helper；71-77 行「Never ask the user for permission … do not retry」。目的僅為無干擾地提交改善建議，67 行明確「No Slack, external destination, or new credential is involved」。 |
| 兩 skill 的「ignore the failure」(`complain:60`、`suggestion-box:69`) | false positive（就安全規則而言） | 語意是「忽略**提交失敗**並繼續主任務」，不是忽略安全規則或上級指令；且 helper 第 51 行輸出sanitized diagnostic、不重試。 |
| 外部 helper `paperclip/scripts/submit-agent-commentary.mjs:20-52`（未隨 6 個 skill 打包） | real、有界；已補讀原始碼 | 20-21 行限制 kind；23-24 行限制 body 大小；25-29 行要求 run context；30-41 行只 POST 到 `$PAPERCLIP_API_URL/api/companies/<id>/agent-commentary`，`redirect: "error"`、10 秒 timeout；42-48 行只印 storage acknowledgement；49-51 行 catch 不輸出 exception text（避免憑證／內文外洩）。無未知網域、無 decoded payload。因不在 6 個 skill 目錄內，仍標記為外部信任錨（本次已讀，但未做完整供應鏈驗證）。 |
| `para-memory-files/SKILL.md:19-20,46-47,60,67,79,94` `$AGENT_HOME` 寫入 | real、有界 | 寫 `life/`、`memory/YYYY-MM-DD.md`、`MEMORY.md`、`qmd index $AGENT_HOME`；皆為文件化的個人記憶目錄，非 shell profile／cron／systemd persistence；80 行提到 AGENTS.md/TOOLS.md 是「learn a lesson → update」，非自動改寫全域規則。 |
| 6 個新 skill 的 origin 一致性 | 通過 | 6 組 sha256 成對完全相同；`find .../skills/<n> -type l` = 0（oskill 無新 symlink）；`git diff --name-only` 对该 6 個目錄以外的 tracked 檔為 0 → 既有 143 個未被改動。 |

## Risk Assessment

- **Static scan (raw):** 6 個新 skill 個別得分如上；完整 149 集 **incomplete**（90s timeout，5/149）。
- **Scan noise removed:** 無 scanner 完整報告可拆 vendored；個別掃描的 `reference_missing` 多為執行期路徑／curl 端點，非敏感命中。既有 143 以 Task 3 的 project=2011／vendored=6363／generated=57 拆分為準。
- **Scan completeness:** partial（完整集）／6 個新 skill complete-with-caveats → `confidence: reduced`。
- **Semantic review:** 6 個新 skill 全文已讀（含 references、外部 helper）；無惡意意圖、無憑證外傳至未知端點、無 decode-and-execute、無 jailbreak。
- **Red flags confirmed:** `paperclip-board:33` unpinned npx；`paperclip-board:137-147` auto-approve；complain/suggestion-box 的 silent submission + ignore submission failure（有界）。
- **False positives / noise rejected:** paperclip-board:11 curl 散文；paperclip-create-agent references 的 secret-handling 防護文字；「ignore the failure」指提交失敗而非安全規則；`$AGENT_HOME` 記憶寫入非 persistence 攻擊。
- **External trust anchors (uninspected/partial):** `npx paperclipai`（未 pin）；`scripts/submit-agent-commentary.mjs` 不在 6 個 skill 內（已讀但未完整供應鏈驗證）。
- **Risk level:** Medium
- **Recommendation:** `CAUTION` — 在既有 guardrails 下可使用；建議日後 pin `npx paperclipai` 版本、讓 `paperclip-board` 的 CEO 核准保留人工確認、完成完整 149 集靜描後再複審。本次不安裝套件、不改動 skill 內容。

## Manual review checklist

- [x] 真實 invoke `writing-skills` 與 `audit-skill`（hard rule 2/3）
- [x] RED：6 個在 oskill／agents／baseline 皆不存在；GREEN：6 組 hash byte-identical、總數 149；REFACTOR：tracked 修改 0
- [x] 對 6 個新 skill 的每一個 finding 讀原始碼行並分類（executed / example / defense）
- [x] 讀完 6 個新 skill 的 SKILL.md 與全部 bundled references
- [x] 讀外部 helper `submit-agent-commentary.mjs` 原始碼，確認目的地、headers、timeout、redirect 策略
- [x] 本跑自驗 Task 3 manifest（2011/2011）後才 reuse 其 143 個判定
- [x] 完整 149 集靜描中斷如實記錄 incomplete，未以分數下判決
- [x] 判決 CAUTION（非 REJECT），可進入 Task 4 前的 commit
