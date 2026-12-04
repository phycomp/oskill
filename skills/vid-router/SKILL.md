---
name: vid-router
description: >
  影片家族 parent / 單一入口：依目標把 request route 到既有 vid-xxx／xxx-vid／video-* 家族技能、video-autopilot 全流程、remotion-* 製作技能（以及 video-agent-* 團隊角色），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks about video production/editing/download/translate/understanding, YouTube workflow, video-agent team roles, Remotion composition/rendering, or which video skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# Vid Router — 影片家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。vid-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際製作／剪輯／渲染由 hooked child skill 承接。整合範圍：本機 `vid-xxx`／`xxx-vid`／`video-*` 家族、`video-autopilot`、`remotion-*` 系列。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

vid-router 是影片家族的 **parent / 單一入口**：使用者提出影片相關需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 影片全流程自動化／長片+shorts／證據閘門／creator 設定工作流程 | `video-autopilot` | 單一原子任務（剪輯/下載/翻譯）→ 直接 hook 該 child |
| 影片團隊調度／「開始製作影片」／「影片專案狀態」／多 agent 編排 | `video-agent-producer` | 單一角色任務 → hook 對應 `video-agent-*` |
| YouTube 影片製作／腳本／分鏡／鏡頭表／SEO／發布工作流程／影片閉環 | `yt-vid` | 純 Remotion → `remotion-*`；純剪輯 → `video-edit` / `video-use` |
| 從 YouTube/網站下載影片音訊／解密字幕／取中繼資料（無 API key） | `video-download` | 只要理解內容 → `video-understand` |
| 本地理解影片內容／Whisper 轉錄／擷取關鍵幀／無 API key 取得內容 | `video-understand` | 要下載 → `video-download` |
| 本地剪輯（裁切/合併/縮放/变速/疊字/抽音/壓縮/轉檔，ffmpeg） | `video-edit` | 對話式剪輯/調色/燒字幕 → `video-use` |
| 對話式剪輯／調色／生成疊加動畫／燒錄字幕（production-correctness） | `video-use` | 純 ffmpeg 批次 → `video-edit` |
| 翻譯並配音既有影片／唇音同步／多語版本（HeyGen）／純音訊翻譯 | `video-translate` | — |
| 影片市場分析／上傳頻率建議／頻道主題設定／主題比較 | `video-market-analysis` | 抖音數據 → `video-agent-operator` |
| 腳本＋分鏡＋字幕完整工作流（轉場同步與內容充實） | `video-script-storyboard` | 團隊逐句分鏡 → `video-agent-storyboarder` |
| 完整短片 pipeline（口白+字幕+轉場+圖片搜尋+內容充實+1 分鐘短片） | `video-production-pipeline` | — |
| 專業影片 autonomously（claude-code-video-toolkit：full setup→Remotion→render） | `video-toolkit` | brief/spec 快速路徑 → `video_toolkit` 快速工具 |

### Remotion 家族（remotion-*，依 goal 再分）

| Goal | Hook | Skip when |
|---|---|---|
| Remotion 專案慣例／自訂轉場／共用元件／框架核心知識 | `remotion` + `remotion-best-practices` | 文件查詢 → `remotion-docs` |
| 建立新 Remotion 影片／作曲結構 | `remotion-create` | 市場元件 → `remotion-markup` |
| 內容/動畫/特效最佳實踐／markup | `remotion-markup` | 互動性 → `remotion-interactivity` |
| 字幕轉錄/顯示/動畫 | `remotion-captions` | 多媒體 Mediabunny → `remotion-multimedia` |
| 地圖動畫／多媒體／互動性／SaaS app／預覽／渲染匯出 | `remotion-maps` / `remotion-multimedia` / `remotion-interactivity` / `remotion-saas` / `remotion-studio` / `remotion-render`（依 goal） | — |
| 升級 Remotion／授權條款／文件搜尋 | `remotion-upgrade` / `remotion-license` / `remotion-docs`（依 goal） | — |
| 瀏覽器錄製/社群登入流程→WebM/MP4 注入 Remotion | `remotion-cast2svg` / `remotion-social`（依 goal） | — |
| 既有 Remotion composition 明確移植到 HyperFrames HTML | `remotion-to-hyperframes` | 新 HyperFrames 作曲 → `hyperframes`（跨家族） |

### video-agent-* 團隊角色（video-agent-producer 調度或單一任務直接 hook）

| Goal | Hook |
|---|---|
| 數據分析／抖音多帳號／下期選題 | `video-agent-operator` |
| 素材搜集／網頁+YouTube 字幕／整理大綱 | `video-agent-researcher` |
| 逐字稿／文字內容／敘事節奏 | `video-agent-writer` |
| 逐句分鏡表／畫面設計（Gemini Flash） | `video-agent-storyboarder` |
| 配音/語音/字幕（MiniMax/Edge/ElevenLabs/自錄） | `video-agent-voice` |
| 2K 圖片素材（GPTIMG2） | `video-agent-visual` |
| 時間軸／達芬奇 DaVinci Resolve 導入 | `video-agent-editor` |
| 發布元資料／標題描述標籤 BGM／引用出處 | `video-agent-publisher` |
| 剪映/CapCut 草稿 | `video-agent-jianying-editor`（DEPRECATED → `video-agent-editor`）|

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 跨 goal（例：影片全流程 + Remotion 渲染）→ producer/autopilot 主導順序，parent 只處理銜接。
- 邊界語意（children 已宣告）：
  - `video-toolkit` vs `video_toolkit`：full setup→render 用前者；brief/spec 快速路徑用後者。
  - `video-edit`（ffmpeg 批次）vs `video-use`（對話式）→ 依是否需調色/疊加/燒字幕判定。
  - `video-download`（取得）vs `video-understand`（理解）→ 依 goal 分流，不廣播。
  - `video-agent-jianying-editor` 已 DEPRECATED → 僅供回溯，不為現行 hook 目標。
- parent 不自行產出影片；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child 群 | 成員 | 狀態 |
|---|---|---|
| 全流程／調度 | `video-autopilot`、`video-agent-producer`、`yt-vid` | 活動 |
| 素材取得／理解 | `video-download`、`video-understand`、`video-agent-researcher`、`video-agent-operator` | 活動 |
| 腳本／分鏡 | `video-script-storyboard`、`video-agent-writer`、`video-agent-storyboarder`、`video-market-analysis` | 活動 |
| 配音／視覺 | `video-agent-voice`、`video-agent-visual` | 活動 |
| 剪輯／翻譯 | `video-edit`、`video-use`、`video-agent-editor`、`video-translate` | 活動（`video-agent-jianying-editor` deprecated） |
| Pipeline／工具 | `video-production-pipeline`、`video-toolkit`、`video_toolkit` | 活動 |
| 發布 | `video-agent-publisher` | 活動 |
| Remotion | `remotion`、`remotion-best-practices`、`remotion-create`、`remotion-markup`、`remotion-captions`、`remotion-multimedia`、`remotion-maps`、`remotion-interactivity`、`remotion-saas`、`remotion-studio`、`remotion-render`、`remotion-cast2svg`、`remotion-social`、`remotion-docs`、`remotion-license`、`remotion-upgrade`、`remotion-to-hyperframes` | 活動 |

- **不另開發**：以上 child 全部既有本機技能；vid-router 不新建重複領域技能。
- **跨家族**：HyperFrames 家族（`hyperframes` / `hyperframes-core` / `hyperframes-cli` / `hyperframes-animation` / `hyperframes-creative` / `hyperframes-media` / `hyperframes-registry`）由 `hyperframes` 入口 owning，vid-router 僅在 `remotion-to-hyperframes` 明確移植時導向；Shorts 家族（`shorts-pipeline` / `shorts-production` / `shorts-acceptance` / `shorts-upload-troubleshooting`）由 `shorts-pipeline` owning；不納入本 router hook 以避免重複父節點。

## 3. 功能集合（Function Set）

影片家族功能模組映射到 child：

1. **全流程／調度** — `video-autopilot` / `video-agent-producer` / `yt-vid`。
2. **素材** — `video-download` / `video-understand` / `video-agent-researcher` / `video-agent-operator`。
3. **腳本分鏡** — `video-script-storyboard` / `video-agent-writer` / `video-agent-storyboarder`。
4. **配音視覺** — `video-agent-voice` / `video-agent-visual`。
5. **剪輯翻譯** — `video-edit` / `video-use` / `video-agent-editor` / `video-translate`。
6. **Pipeline** — `video-production-pipeline` / `video-toolkit` / `video_toolkit`。
7. **Remotion 製作** — `remotion-*` 系列。
8. **發布** — `video-agent-publisher` / `video-market-analysis`。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與影片家族盤點對齊（vid-xxx／xxx-vid／video-* + video-autopilot + remotion-* 分群）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突）。
4. **Verify** — allow-list SSOT 同步（vid-router 納入）+ hook 目標存在性驗證（含 deprecated 標註排除）。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `quant-xxx` | `quant-router`（parent） | 量化金融；頻道選題 `quant-channel`、影片製作 hook 本家族 `yt-vid` |
| `hyperframes` | `hyperframes`（parent/entry） | HyperFrames 作曲/渲染；僅 `remotion-to-hyperframes` 明確移植時導向 |
| `shorts-*` | `shorts-pipeline`（parent） | Shorts 端到端流程（選題→製作→驗收→上傳） |
| `sci-xxx` | `sci-router`（parent）→ `sci-sediment` | 研究驗證／成果沉澱 |
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。

## 6. Evolution — darwin-skill 進化規則（E0–E3 + 棘輪）

採 `darwin-skill` 3.0：**文件好不好不算數，裝上後 agent 同件工作是否真的更好才算數**。

| 階段 | 動作 | 輸出 |
|---|---|---|
| **E0 體檢** | `darwin.py check` 掃影片家族，出排序表（診斷用，不做決策） | 錯誤警告排名 |
| **E1 讀評** | 獨立評委按 9 維 rubric 讀 SKILL.md | 先改誰、可能毛病 |
| **E2 實跑** | 獨立 agent 照 skill 幹活，盲評產出 | keep / revert 決策（至少到此） |
| **E3 真機** | 在真實環境跑一遍（操作真系統必做） | 可交付判定 |

- **棘輪（ratchet）**：只保留 E2 實測有增益的編輯，其餘 revert；不得凭「看起來更完整」保留。
- **9 維 rubric（總分 100）**：診斷與排序用，**不決定留不留**；留不留由 E2 增益決定。
- **分支／備份**：進化模式下建分支 `auto-optimize/YYYYMMDD-HHMM`；非倉庫則複製帶時間戳備份。
- **human checkpoint**：不可逆／對外動作前需顯性確認（🔴/STOP/CHECKPOINT）。
- **復測**：模型升級或 skill 長期未動後，用已存測試集重跑 Phase 2，與 `results.tsv` 上次增益對比。

## Version Log
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構影片家族（vid-xxx／xxx-vid／video-* + video-autopilot + remotion-*）；明確 parent/child、need-based predicate、children 邊界語意、跨家族父節點表、E0-E3 進化棘輪；`video-agent-jianying-editor` deprecated 標註不為現行 hook。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：vid-router 納入改 allow-list 後同步 chain-skill / skill-family 索引。
- 不另開發：child 全部既有本機技能；HyperFrames / Shorts 家族各有自己的 parent，不重複 hook。
