---
name: moli-browser
description: 使用 Moli（lexmount Rust 無頭瀏覽器，`moli` 指令）做快速截圖與頁面自動化，並與 Chrome／Chromium 分工驗證：Moli 適合一般頁面抓取與截圖（快、省記憶體），涉及影片播放／字幕軌呈現時須用 Chrome／Chromium 驗證（Moli 會截到灰底黑幀、無字幕浮層）。Triggers: moli, Moli 瀏覽器, 無頭瀏覽器, headless browser, 瀏覽器自動化, 截圖驗證, screenshot, Chrome vs Chromium, 瀏覽器效能比較, st.video 字幕驗證, 字幕不顯示排查, textTracks cues.
version: 1.0.0
allowed-tools: Read, Grep, Glob, Bash
---

# Moli Browser — Moli 無頭瀏覽器使用與選型

Moli 是 lexmount 的 Rust 無頭瀏覽器引擎（本機 `/usr/local/bin/moli`，v1.1.31，~113 MB 單一 binary），為 AI agent 自動化設計：`fetch`（抓取／截圖／JS 評估）與 `serve`（CDP／WebDriver）兩種模式。本技能沉澱 2026-12-10 在本機 Streamlit 演示（innobiz-quantum demo）上的實測結論：**一般自動化用 Moli，影片／字幕驗證用 Chrome 或 Chromium**。

## 快速路由

| 需求 | 作法 |
|------|------|
| 一般頁面截圖（快） | `moli fetch --realtime --wait domcontentloaded --wait-selector "<sel>" --dump screenshot --viewport 1400x900 <URL> > out.png` |
| 頁面 JS 未就緒截到白畫面 | 不要用 `--wait idle`（WebSocket 長連線永不 idle，逾時 25s）；改 `--wait-selector` 等目標元素出現 |
| 影片幀／字幕驗證 | 用 Chromium：`chromium --headless=new --screenshot=... --virtual-time-budget=15000 <URL>`；字幕軌以 `textTracks[0].cues.length` 與 `activeCues` 實測 |
| 頁面內容抽取 | `moli fetch --dump markdown|semantic_tree|json <URL>`（結構優先，無需 layout） |
| 自訂 JS 評估 | `moli fetch --eval "<expr>" <URL>` 或 `--eval-file`（長腳本走檔案，避免命令列長度限制） |

## 鐵律

1. **截圖必須等元素，不要等 idle**：`moli fetch` 預設截圖需 `--lazy` 或 `--realtime`；Streamlit 等具 WebSocket 的頁面 `--wait idle` 必逾時（實測 25.0s、`Error: fetch readiness timed out ... waiting for idle`）。正解：`--wait domcontentloaded --wait-selector "<css>"`（如 `"video"`、`"section[data-testid='stSidebar']"`）。
2. **Moli 不驗證影片與字幕**：Moli 截圖中 `<video>` 為灰底（無解碼幀）、無字幕浮層——其媒體管線不呈現播放狀態。涉及 `st.video`、字幕軌、播放進度之斷言，一律用 Chrome／Chromium 實測（Playwright 驅動系統 chromium 亦可）。
3. **字幕軌「有建立」≠「有內容」**：Streamlit `st.video(..., subtitles=...)` 在瀏覽器建立 `<track kind=captions>` 且 `mode=showing`，但 `textTracks[0].cues.length` 可能為 0（Moli 截圖時如此）。驗證字幕須三查：(a) `cues.length > 0`；(b) 播放中 `activeCues` 非空；(c) VTT 實檔回 HTTP 200 且內容正確。只查 track 元素存在會誤判通過。
4. **效能數字須註明量測方法**：秒數受等待策略影響（Chrome/Chromium 的 `--virtual-time-budget=15000` 會吃滿虛擬時間）。比較時固定同一頁面、同一 viewport、同一等待條件，各跑 ≥3 次取中位數，並報告峰值 RSS（`os.wait4` 的 `ru_maxrss`）。

## 效能比較基準（2026-12-10，本機實測）

頁面：`http://localhost:8532/`（innobiz-quantum Streamlit demo，viewport 1400×900），各 3 次中位數：

| | Moli 1.1.31 | Chromium 158 | Google Chrome 159 |
|---|---|---|---|
| 完成截圖時間 | **1.43s** | 30.5s | 28.3s |
| 峰值記憶體 (RSS) | **144 MB** | 262 MB | 284 MB |
| 截圖結果 | 頁面完整；影片灰底、無字幕 | 播放器控件出現，黑幀 | 播放器控件出現，黑幀 |

- Moli 約為 Chromium 的 **1/21 時間、1/2 記憶體**——一般自動化首選。
- Chrome 與 Chromium 接近（Chrome 略快、略耗記憶體 8%）。
- 兩者皆需 `--virtual-time-budget` 等待 JS 渲染，絕對秒數含虛擬時間預算，不可解讀為純載入速度；實務差異在「有無媒體驗證能力」。

## 安裝

```bash
# 本機已裝：/usr/local/bin/moli (v1.1.31)。重裝：
curl --proto '=https' --tlsv1.2 -fsSL https://github.com/lexmount/moli/releases/latest/download/moli-installer.sh | sh
moli --version
```

## 與其他技能的關係

- `toolkit-viz`：其 B.5/B.6（st.video 須帶字幕）驗證需在真瀏覽器進行——Moli 截圖不足以驗字幕，須用 Chromium／Chrome（見鐵律 2、3）。
- `yt-vid`：發佈前字幕驗證同理；YouTube 後台字幕狀態 `serving` ≠ 本機播放器呈現。
- `viz-router`：「檢視成果」截圖驗證優先 Moli（快），媒體類成果改 Chromium。

## 版本

- 1.0.0（2026-12-10）：初版。沉澱 Moli vs Chrome vs Chromium 實測（Streamlit demo 頁面截圖與效能）、截圖等待策略（wait-selector 取代 wait idle）、字幕軌三查驗證法。
