---
name: paperclip-router
description: >
  公司營運與市場家族 parent / 單一入口：依目標把 request route 到既有 paperclip-*（Paperclip 公司/agent 平台治理、任務派送、部署、啟動）與 market-*/marketing-*（行銷策略、內容、頻道、合作、心理、顧問）技能，本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks about Paperclip tasks/agents/company governance/deployment, marketing plans/ideas/council/psychology/loops, co-marketing/influencer/community/email/TikTok marketing, product-marketing context, or which paperclip/market skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# Paperclip Router — 公司營運 + 市場家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。paperclip-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際的平台操作／行銷產出由 hooked child skill 承接。整合範圍：本機 `paperclip-*` 家族（公司/agent 組織骨架）+ `market-*`／`marketing-*` 家族（行銷職能），兩者組成「公司營運 + 市場」複合家族。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

paperclip-router 是「公司營運 + 市場」家族的 **parent / 單一入口**：使用者提出相關需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

### Paperclip 平台治理群（paperclip-*）

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| Paperclip 任務／心跳／交付文件或檔案／更新完成或阻塞／控制平面 API（assignments/comments/approvals/routines）／公司治理 | `paperclip`（本體） | 董事會層級決策 → `paperclip-board` |
| 董事會成員視角：onboarding／公司或 agent 管理／核準／任務監控／成本監管／工作產出審查 | `paperclip-board` | 單一任務執行 → `paperclip` |
| 把已授權計劃轉成工作：判斷是否需委派、連結 owner 與真實依賴 | `paperclip-converting-plans-to-tasks` | 要建立新 agent → `paperclip-create-agent` |
| 建立新 agent／檢查 adapter 設定／比較 agent 設定／擬 prompt/config／提交聘用請求 | `paperclip-create-agent` | 已是既有 agent 的任務 → `paperclip` |
| 部署 Paperclip 到 self-hosted：安裝／啟動 server／建公司／聘用 agent／驗證生命週期／部署疑難 | `paperclip-deploy-push` | 單純本機安裝/開機自啟 → `paperclip-launch` |
| 本機安裝／啟動／登出或重開機後自動運行／修復無法啟動的 Paperclip 服務 | `paperclip-launch` | 遠端/self-hosted 部署 → `paperclip-deploy-push` |

### 行銷職能群（market-* / marketing-*）

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 建立／更新產品行銷 context 文件（`.agents/product-marketing.md`：產品／受眾／定位／品牌語氣）— 其他行銷技能的前置 | `product-marketing` | 已有 context → 直接進對應行銷技能 |
| 完整行銷計劃：13 段 AARRR／TAM-SAM-SOM／90 天或 12 個月 roadmap／fCMO 計劃 | `marketing-plan` | 只要點子 → `marketing-ideas` |
| 行銷點子／成長構想／「how to market」／創意發想（技能庫 139 ideas） | `marketing-ideas` | 要結構化計劃 → `marketing-plan` |
| 多位行銷大師視角／advisory board／「Seth Godin 會怎麼做」／辯論評審 | `marketing-council` | 單一心理原則 → `marketing-psychology` |
| 心理學／心智模型／認知偏誤／說服／行為科學／why people buy／framing/nudge | `marketing-psychology` | 頁面 CRO → 跨家族 `cro`（不在本 router） |
| 週期性自動運行的行銷工作流／每週回顧／廣告疲勞檢查／always-on agent／SEO operator | `marketing-loops` | 單次行銷任務 → 對應單一技能 |
| 共同行銷：尋找夥伴／聯合活動／整合行銷／交叉推廣／co-brand | `co-marketing` | 網紅付費合作 → `influencer-marketing` |
| 網紅／創作者／大使合作：尋找審核／交易結構／brief／揭露合規／ROI | `influencer-marketing` | 社群自發倡議 → `community-marketing` |
| 線上社群策略／Discord/Slack／論壇／community-led growth／品牌倡議者 | `community-marketing` | 付費合作 → `influencer-marketing` |
| Email 行銷自動化：活動建立／sequence／A/B／deliverability／分析 | `email-marketing` | 生命週期多封郵件 → `emails`（跨家族）；冷郵件 → `cold-email` |
| TikTok 內容策略／影片創作工作流程／發布優化／分析 | `tiktok-marketing` | 通用影片製作 → `vid-router`；Shorts → `shorts-pipeline` |
| 逆向工程他人成長／growth teardown／「X 怎麼成長」／funnel hack／複製 playbook | `reverse-engineer-marketing` | 靜態競爭對手側寫 → `competitor-profiling`（跨家族） |
| 影片市場分析／上傳頻率建議／頻道主題設定／主題比較 | `video-market-analysis`（**主父節點 vid-router**；行銷視角可參考本 router，不重複 hook） | 影片脈絡 → `vid-router` |

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 跨 goal（例：paperclip 部署 + 建立 agent；行銷計劃 + email sequence）→ 依上表順序逐項 hook，parent 只處理銜接。
- 典型閉環：`marketing-plan`（策略）→ `product-marketing`（context 前置）→ `marketing-loops`（週期執行）；paperclip 側 `paperclip`（任務）→ `paperclip-converting-plans-to-tasks`（委派）→ `paperclip-create-agent`（聘用）。
- 邊界語意（children 已宣告）：
  - `paperclip-launch`（本機安裝/開機自啟）vs `paperclip-deploy-push`（self-hosted 部署/驗證生命週期）→ 依本機/遠端判定。
  - `paperclip`（單一任務/心跳）vs `paperclip-board`（董事會治理/成本/核準）→ 依治理層級判定。
  - `product-marketing` 是其他行銷技能的 context 前置，不是完成品產出。
  - `marketing-ideas`（發想）vs `marketing-plan`（結構化 13 段計劃）→ 依是否需要 roadmap/預算/里程碑判定。
  - `co-marketing`（夥伴聯合）vs `influencer-marketing`（網紅付費/合作）vs `community-marketing`（社群自發）→ 依關係型態判定。
  - `video-market-analysis` 主父節點為 `vid-router`，本 router 僅行銷視角參考，避免雙父節點。
- `paperclip-create-agent` 在 `.agents/skills` 與 `.claude/skills` 雙路徑存在，hook 時以 `.agents/skills` 為主來源。
- parent 不自行操作平台或產出行銷內容；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child 群 | 成員 | 位置 | 狀態 |
|---|---|---|---|
| Paperclip 平台 | `paperclip` | `.claude/skills` | 活動 |
| Paperclip 治理 | `paperclip-board`、`paperclip-converting-plans-to-tasks` | `.claude/skills` | 活動 |
| Paperclip agent/部署 | `paperclip-create-agent`（`.agents`+`.claude` 雙路徑）、`paperclip-deploy-push`、`paperclip-launch` | `.agents/skills` | 活動（`paperclip-launch` 在 allow-list） |
| 行銷 context／策略 | `product-marketing`、`marketing-plan`、`marketing-ideas`、`marketing-council`、`marketing-psychology`、`marketing-loops` | 本機 skills | 活動 |
| 行銷關係／頻道 | `co-marketing`、`influencer-marketing`、`community-marketing`、`email-marketing`、`tiktok-marketing` | 本機 skills | 活動 |
| 行銷研究 | `reverse-engineer-marketing`、`video-market-analysis` | 本機 skills | 活動（`video-market-analysis` 主父 `vid-router`） |

- **不另開發**：以上 child 全部既有本機技能；paperclip-router 不新建重複領域技能。
- **allow-list 處理**：僅 `paperclip-router` 本身納入 SSOT（本機開發）；`paperclip-*`/`market-*` child 多為既有安裝技能，不重複寫入 allow-list（與 vid 家族一致處理）。`paperclip-launch` 原已在 allow-list，保留。

## 3. 功能集合（Function Set）

1. **Paperclip 任務/治理** — `paperclip` / `paperclip-board` / `paperclip-converting-plans-to-tasks`。
2. **Paperclip agent/部署** — `paperclip-create-agent` / `paperclip-deploy-push` / `paperclip-launch`。
3. **行銷 context/策略/顧問** — `product-marketing` / `marketing-plan` / `marketing-ideas` / `marketing-council` / `marketing-psychology` / `marketing-loops`。
4. **行銷關係/頻道** — `co-marketing` / `influencer-marketing` / `community-marketing` / `email-marketing` / `tiktok-marketing`。
5. **行銷研究** — `reverse-engineer-marketing` / `video-market-analysis`（跨家族共享）。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 paperclip/market 家族盤點對齊（paperclip-* + market-*/marketing-* 分群，跨家族重複標註）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突、無雙父節點）。
4. **Verify** — allow-list SSOT 同步（paperclip-router 納入）+ hook 目標存在性驗證。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `vid-xxx` / `remotion-*` / `video-autopilot` | `vid-router`（parent） | 通用影片製作／腳本／剪輯／Remotion；`tiktok-marketing` 影片製作層導向 vid-router |
| `shorts-*` | `shorts-pipeline`（parent） | Shorts 端到端流程 |
| `quant-xxx` | `quant-router`（parent） | 量化金融；頻道選題 `quant-channel` |
| `sci-xxx` | `sci-router`（parent）→ `sci-sediment` | 研究驗證／成果沉澱 |
| 行銷頁面 CRO／定價／copy／冷郵件／生命週期郵件 | 各有明確 skill（`cro` / `pricing` / `copywriting` / `cold-email` / `emails`） | 單一職能技能，不由本 router hook，僅在行銷計劃中引用 |
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。
- `video-market-analysis` 主父節點 `vid-router`，本 router 不重複 hook。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構「公司營運 + 市場」家族（paperclip-* + market-*/marketing-*）；明確 parent/child、need-based predicate、children 邊界語意、跨家族父節點表、E0-E3 進化棘輪；`video-market-analysis` 主父標為 `vid-router` 避免雙父節點；`paperclip-create-agent` 雙路徑標註。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：僅 paperclip-router 本身納入；child 多為既有安裝技能不重複寫入。
- 不另開發：child 全部既有本機技能；影片/Shorts/量化/研究各有自己的 parent，不重複 hook。
