---
name: envprof-evolve-meta-skill
role: Meta-skill m=(ψ,σ,α,π,ε) — envprof-evolve 進化政策
framework: MetaSkill-Evolve §3.2（arXiv:2607.05297）；移植自 vid-evolv/meta-skill/
status: bootstrap（branch state 初始化），未實跑進化，無增益實測
---

# Meta-Skill m = (ψ, σ, α, π, ε) — envprof-evolve 進化政策

> 來源：arXiv:2607.05297 §3.2（MetaSkill-Evolve），移植自 `vid-evolv/meta-skill/`。
> 本目錄為**規格沉澱 + bootstrap**，五檔各自是 Markdown agent 程式（格式與 task skill 相同），由同五代理管線消費。
> **尚未跑過 evolution，無實測增益**；此處定義契約與職責，不假裝執行過。

## 與 vid-evolv 的差異（領域移植）

| 項目 | vid-evolv（影片域） | envprof-evolve（SOP 治理域） |
|---|---|---|
| task skill s | 短片產製 SOP | `envprof-evolve/SKILL.md`（G0–G7 + Q1–Q42） |
| 失敗案例 f | 低分影片 | 低治理合規分的 session 沉澱／治理案例 |
| φ 標籤 | SYNC_DRIFT 等影片瑕疵 | `psi.md` 的 8 個治理缺口標籤 |
| U rubric | 影片品質 100 分 | **治理合規 100 分**（見下） |
| 資料注入 | quality.json / trace.jsonl | 唯讀 session DB（`sssn-seek`）＋ audit/manifest |
| 寫入開關 | ε 直接寫 s | **G6 / sssn-seek Proposal mode：先 proposal，人工核准才由 `rev-skill` 改 s** |

| 符號 | 檔案 | 角色 | 讀取 trace 欄位 | 輸出 |
|---|---|---|---|---|
| ψ | `psi.md` | Analyzer | φ 標註 vocab + session 證據 | diagnosis + tag φ |
| σ | `sigma.md` | Retriever | φ + branch | inspirations I |
| α | `alpha.md` | Allocator | h + P̂ | child budget K |
| π | `pi.md` | Proposer | (f, a, I, K) | edits δ（每 child 一個）|
| ε | `epsilon.md` | Evolver | s + δ | proposal / 核准後寫入 + hash 驗證 |

## U rubric（治理合規 100 分，rule-based）

| 維度 | 權重 | 證據來源 |
|---|---:|---|
| allow-list 註冊 | 10 | `self-developed.list` 精確比對 |
| version frontmatter | 10 | `SKILL.md` frontmatter |
| Logic check | 15 | `SKILL.md` 末尾 |
| Entry 錨點（parent 正確） | 15 | `SKILL.md` Entry + parent 技能 hook |
| MANIFEST 判定 | 10 | 衍生檔存在性 + 兩向 comm |
| G2 drift 對帳 | 10 | 與 `dev-skill:D5` 一致 |
| G6 proposal gate | 15 | session 推導只出 proposal、人工核准 |
| session 證據 | 15 | session id + 逐字引文 + measured/inferred/insufficient |
| **合計** | **100** | **低於 70 不得交付；每維度须有證據欄** |

## 快迴圈（每次迭代，均為 task skill）

1. 還原 branch 快照 (s, m) 到工作目錄（SQLite/trace 才是真相，不用 working tree）。
2. 在 training case 取最低分案例 f（high-signal，來自 session 注入或 audit）。
3. Analyzer(ψ) → Retriever(σ) → Allocator(α) → Proposer(π, K 個) → Evolver(ε)。
4. 每個 child 在 validation 得 ΔU = 自評總分差；**ΔU>0 才進 archive**。
5. session 推導的 δ 只寫 proposal md；核准後才由 `rev-skill` 套用並重算 hash/manifest。

## 慢迴圈（每 H=2 次迭代，演化 m 自身）

1. 取最近 H 個 descendants 的 ΔU 平均 → P̂(m|s)。
2. 將 tags/diagnoses/outcomes 重構成合成 meta-failure trace f_m。
3. **同一五代理管線**改作用於 `meta-skill/*.md`（全部五檔一起改，保持 coherence）。
4. 每個 branch 持有自己的 m；跨 lineage 只透過 σ 的 meta-retrieval 傳播。

## Frontier（Eq.4）

v* = argmax[η₁ U_v + η₂ P̂_v + η₃ N_v]，N_v = 1/(1+times_selected_v)。
- η₁=0 → 信任單 child 噪音；η₂=0 → 鎖死高 U 停滯點；η₃=0 → 塌縮到單 lineage。
- **K 與 η 選擇须寫入 trace，不可隱式決定。**

## Guardrails（不可動）

1. 不改 `envprof-evolve` 四項不可動（繁中硬規則／憑證政策／push 前人工確認／audit gate）。
2. 不改 Q1–Q42、不新增 router；parent 仍為 `skill-family`（單向 hook）。
3. session 推導變更只出 proposal；人工核准前不碰 `SKILL.md`。
4. 不虛構分數與 gain：無 E2 盲評即標「未驗證」，不可用推演補分。
5. 唯讀注入 session DB（`mode=ro`）；不寫入任何 token／私鑰／session cookie。
6. 本目錄不 push、不上傳、不建 automation。

## 邊界（如實標註）

- 本版不引入新模型／目標；五代理共用既有 backbone。
- 管線 roles/wiring 固定（論文限制），只演化 s 與 m 的內容。
- 真實環境未驗證；bootstrap 無 gain。無 E2 盲評 + E3 實跑則**不宣稱**進化增益。
- 可選 LLM 背誦僅做文字候選，必须 rule/人工覆核；與 `vid-evolv` 實測一致（本地 OLMoE 7B 曾有語意偏移）。
