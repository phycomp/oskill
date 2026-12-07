# 自行開發技能清單（可攜）

> 本檔由 `self-developed.list`（唯一 allow-list SSOT）與各技能 `SKILL.md` frontmatter 自動產生。
> 其它 host clone 本 repo 後，執行 `bash bootstrap.sh` 即可掛載所有技能。

## 使用方式（其它 host）

```bash
git clone git@github.com:phycomp/oskill.git ~/oskill
cd ~/oskill && bash bootstrap.sh
```

`bootstrap.sh` 在 `$HOME/.agents/skills`、`$HOME/.opencode/skills`、`$HOME/.claude/skills`
建立指向 `$HOME/oskill/skills/<name>` 的 symlink（幂等，已存在的真實目錄不覆蓋）。

## 清單（39）

| # | 技能 ID | 版本 | 用途 |
|---|---|---|---|
| 1 | `thesis-evolve` | (none) | Use when 使用者提到「論文」或「草稿」，要以中英文雙版本撰寫或修改科學論文／學位論文、分析草稿內容、寫作論文，需要去除 AI 味、讓內容順暢自然，或不確定何時該用 nature-writing、natural-w |
| 2 | `assign-maus` | (none) | Use when deploying or assigning work through OpenMausBot MCP: creating role-based bots, grouping them into a c |
| 3 | `audit-skill` | (none) | Security gate for finding/installing EXTERNAL skills, publishing, and re-review baselines. NOT a hook for deve |
| 4 | `dev-skill` | 1.0.0 | 技能開發編排 SOP：從零建立新技能並同時建立 parent-child 鏈、同步 allow-list／交叉索引／changelog 的一條龍流程。 Use when 要把一個開發工作流（如「skill-family  |
| 5 | `distill-router` | 1.0.0 | 蒸餾／沉澱家族 parent / 單一入口：依目標把 request route 到既有 *-distill 與蒸餾沉澱技能（file-distill 目錄主題沉澱、topic-distill 主題蒸餾 pipeline |
| 6 | `mindmap-viz` | (none) | Use when the user wants to visualize a skill hierarchy / knowledge into an SVG mindmap, or run the demo drawin |
| 7 | `paperclip-launch` | (none) | Install, start, and auto-start Paperclip on this machine. Use when asked to install Paperclip, launch it, keep |
| 8 | `paperclip-router` | 1.0.0 | 公司營運與市場家族 parent / 單一入口：依目標把 request route 到既有 paperclip-*（Paperclip 公司/agent 平台治理、任務派送、部署、啟動）與 market-*/marke |
| 9 | `publish-to-github` | (none) | Publish a local folder (skill, script, or project) to GitHub: initialize git, commit, create a public/private  |
| 10 | `push-env-profile` | (none) | Use when 盤點本機工具/環境/個人設定後要製作成「可攜 OpenCode 環境剖面 kit」、要讓每台 session 自動載入剖面（auto-load profile）、要把剖面可攜到其它主機（environm |
| 11 | `push-repo` | (none) | Use when the user wants a directory turned into its own git repository and pushed to a remote — 「把這個資料夾獨立成一個 r |
| 12 | `push-router` | 1.2.0 | 推送／Git 家族 parent / 單一入口：依目標把 request route 到既有 push-*/\*-push/git-* child skill（通用目錄推 repo、Streamlit 部署、環境剖面上傳 |
| 13 | `quant-channel` | 1.0.0 | 量化／金融頻道經營的 quant 特化 child skill：內容支柱、12 週選題日曆、SEO 標題與標籤、量化頻道 KPI 與差異化定位。Use when the user asks for quant/finan |
| 14 | `quant-router` | 1.1.0 | 量化／投資家族 parent / 單一入口：依目標把 request route 到既有 quant/stock/crypto/valuation child skill（量化交易與頻道、風險回測、量化視覺化、QuantDinger/AtlasCloud 接入、股票分析、 |
| 15 | `quantdinger-atlascloud` | 1.0.1 | QuantDinger 自架 AI 量化交易平台部署 + Atlas Cloud/OpenAI 相容 LLM 後端接入（.env/UI 設定、smoke test、paper-live 安全順序）。Use when 部署/設定 QuantDinger、接 Atlas Cloud。 |
| 16 | `quantum-router` | 1.2.0 | 量子家族 parent / 單一入口：依目標把 request route 到既有 quantum-* child skill（QKD/PQC/ECC、qubit 架構/閘/視覺化、quantum ML、拓撲材料、低溫傳 |
| 17 | `quantum-llm` | 1.1.0 | LLM 驅動量子／電磁計算的 parent skill：當使用者要把 LLM 用於量子模擬、電磁模擬、Meep/FDTD 腳本生成、阻抗／熱負載／傳輸線計算時，載入本 skill 並 hook `em-llm` 執行；自 |
| 18 | `llm-router` | 1.0.1 | LLM 家族 parent / 單一入口：依目標把 request route 到既有 LLM 相關 child skill（本機 LLM backend、雲端免費 LLM API 資源、LLM 驅動電磁／量子計算、ag |
| 19 | `em-llm` | 1.1.0 | Use when the user wants to run local LLM-driven electromagnetic simulation, computation, Meep/FDTD script gene |
| 20 | `envprof-evolve` | 1.2.1 | 將 env-profile 管線與個人技能鏈的「開發→檢視→從對話沉澱→優化」流程沉澱為可重用 SOP。use when 要優化個人技能流程、延續 env-profile 重構、跑 audit/darwin/push g |
| 21 | `evolv-router` | 1.0.0 | 進化家族 parent / 單一入口：依目標把技能進化需求 route 到 evolv-skill（L1 執行）與 darwin-skill（E0-E3 / 9 維 rubric / keep-revert 棘輪規則來源 |
| 22 | `refactor-skill` | (none) | Use when reviewing and refactoring a collection of skills into a non-redundant, modular hierarchy with parent- |
| 23 | `repo-pull` | (none) | Use when cloning or updating a Git repository locally, especially environment-profile repos. Triggers on "git  |
| 24 | `rev-skill` | (none) | Use when reviewing, fixing, patching, or updating an existing agent skill — especially when tempted to skip th |
| 25 | `sci-router` | (none) | Use when a scientific/physical topic must be routed across its lifecycle — local files + arXiv → references/pa |
| 26 | `chain-skill` | (none) | Use when reviewing, refactoring, or modularizing a set of skills into explicit parent-child chains: analyze us |
| 27 | `skill-crud` | (none) | Use when 要建立或退役 agent skill — 整合 skill-creator 的草稿/eval 迴圈、writing-skills 的 TDD 寫作紀律、writing-plans 的任務切分；Creat |
| 28 | `skill-family` | 1.3.1 | Closed-loop skill family router / unified entry point to all self-developed skills (absorbed from skill-router |
| 29 | `skill-gvnor` | (none) | Use when 要建立、審查、稽核、修正、改名、退役或選用 agent skill，且意圖橫跨兩個以上技能治理技能（skill-crud / rev-skill / audit-skill / inspec-skill |
| 30 | `skill-router` | (none) | DEPRECATED → merged into skill-family (2026-11-24). Former triggers: "skill router", "list my skills", "what s |
| 31 | `social-router` | (none) | Use when the user wants social content handled as a closed loop — plan a post, produce copy and assets, publis |
| 32 | `toolkit-viz` | (none) | 統一展示所有蒸餾成果（Streamlit 網站／靜態 HTML／Markdown 索引），含技能盤點與主題儀表板，是本地/Cloud/Pages 部署的展示平台，並確保科研寫作成果在演示工具上以正確數學符號呈現。Use  |
| 33 | `topic-distill` | 1.3.1 | 主題蒸餾通用 pipeline：特定主題 → 本機找出所有檔案（PDF/MD、md5 去重）→ 分析主題成 subtopics → 蒸餾整合成 md 檔案（含來源註記）→ 逐 subtopic 網路搜尋充實 → 沉澱成技 |
| 34 | `topic-router` | 1.0.0 | Use when the user asks about topic distillation/visualization/topic-post, Obsidian note linking/markdown/PARA  |
| 35 | `txt-router` | 1.1.0 | 文件轉換家族 parent / 單一入口：依目標把 request route 到 txt 家族 child skill（純文字→Markdown→PPTX、Markdown→Word、既有 PPTX 編輯/操作，以及由 |
| 36 | `viz-router` | (none) | Use when visualizing skill hierarchies or generating a mindmap of local skills. Triggers on "mindmap", "skill  |
| 37 | `vid-router` | 1.0.0 | 影片家族 parent / 單一入口：依目標把 request route 到既有 vid-xxx／xxx-vid／video-* 家族技能、video-autopilot 全流程、remotion-* 製作技能（以及  |
| 38 | `sssn-router` | 1.0.0 | OpenCode session（對話）家族 parent / 單一入口：依目標把 request route 到既有 sssn-* child skill（列舉 session、匯出 Markdown、跨 sessio |
| 39 | `sssn-watch` | 1.0.0 | 監看 OpenCode session DB 的新增/更新對話與關鍵字命中：以唯讀輪詢（poll）偵測自上次 watermark 後的新 session 或新訊息，輸出變更報告。適合排程/自動化（cron/every）或 |

---

*allow-list 判定以本 repo 的 `self-developed.list` 為準；技能本體在 `skills/<name>/SKILL.md`。*
