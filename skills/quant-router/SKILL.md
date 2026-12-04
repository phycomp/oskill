---
name: quant-router
description: >
  量化／投資家族 parent / 單一入口：依目標把 request route 到既有 quant/stock/crypto/valuation child skill（量化交易與頻道、風險回測、量化視覺化、股票分析、股市主題、加密貨幣研究、DCF 估值、財務模型、投資備忘錄），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks about quant trading, backtesting, risk, technical charts, stock analysis, crypto research, DCF, financial modeling, investment memo, or which quant skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.0.0"
user-invocable: true
---

# Quant Router — 量化／投資家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。quant-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際分析／計算由 hooked child skill 承接。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

quant-router 是量化／投資家族的 **parent / 單一入口**：使用者提出量化或投資相關需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 量化交易／演算法交易／程式交易／策略開發 | `quant-risk-bt` | 頻道選題/SEO/KPI → `quant-channel`；技術分析圖 → `quant-viz` |
| 量化頻道經營／選題日曆／12 週 content plan／量化 SEO 標題／頻道 KPI 定位 | `quant-channel` | 通用影片製作（腳本/分鏡/剪輯/發布）→ `yt-vid`；策略/風控正確性 → `quant-risk-bt` |
| 策略開發 checklists／Kelly／部位配置／最大回撤／回測驗證（no look-ahead、no survivorship、walk-forward、Monte Carlo） | `quant-risk-bt` | 要影片/技術分析圖 → `quant-viz`；要頻道選題 → `quant-channel` |
| 量化視覺化／SVG mindmap／matplotlib／mplfinance K 線／紅漲綠跌台股慣例／RSI／Bollinger／技術分析圖 | `quant-viz` | 策略邏輯與風控 → `quant-risk-bt` |
| 美股／中國 A 股／港股個股基本面＋技術面分析／投資報告 | `stock-analysis` | 台股主題沉澱／ETF 比較 → `stock-market` |
| 台股／美股主題沉澱／ETF 比較（0050/0056）／期權入門（TXO/TEO/TFO）／投資心法／配對交易動態 Beta／量化平台架構／實盤決策節點 | `stock-market` | 單一個股技術分析 → `stock-analysis` |
| 加密貨幣專案分析／tokenomics／on-chain 指標／市場分析研究報告 | `crypto-report` | — |
| DCF 估值模型／內在價值／折現現金流 | `dcf-valuation` | 三表模型 → `financial-modeling` |
| 三表財務模型／損益表＋資產負債表＋現金流量表／財務預測 | `financial-modeling` | 單一 DCF → `dcf-valuation` |
| VC／PE／公開市場投資備忘錄／thesis／risks／recommendation | `investment-memo` | — |

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 跨 goal（例：DCF + 投資備忘錄）→ 依序 hook，parent 只處理順序與銜接，不重複解釋。
- 邊界語意（children 已宣告）：
  - `quant-risk-bt` 明確「Not for YouTube channel operations」→ 頻道選題導向 `quant-channel`、通用影片製作導向 `yt-vid`。
  - `quant-channel` 明確「不 inline 影片製作/風控」→ 影片導向 `yt-vid`、策略正確性導向 `quant-risk-bt`。
  - `quant-viz` 明確「Not for trading strategy logic or risk rules」→ 策略/風控導向 `quant-risk-bt`。
  - `quant-algo-auto` 已 DEPRECATED（2026-11-24）→ 僅供追溯，不為現行 hook 目標。
- parent 不自行產出領域內容；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child | 位置 | 版本／狀態 | 角色 |
|---|---|---|---|
| `quant-channel` | `.agents/skills` | 1.0.0／活動（2026-11-24 新建） | 量化頻道選題／12 週 content plan／SEO／KPI |
| `quant-risk-bt` | `.agents/skills` | 活動 | 策略＋風控＋回測（原 quant-algo-auto 交易面已整合於此） |
| `quant-viz` | `.agents/skills` | 活動 | 量化視覺化 |
| `quant-algo-auto` | `.agents/skills` | DEPRECATED（2026-11-24，not hooked） | 僅供追溯 |
| `stock-analysis` | `.agents/skills` | 1.0.0／活動 | 個股基本＋技術分析 |
| `stock-market` | `.opencode/skills` | 1.0.0／活動 | 台/美股主題沉澱 |
| `crypto-report` | `.agents/skills` | 1.0.0／活動 | 加密貨幣研究 |
| `dcf-valuation` | `.agents/skills` | 活動 | DCF 估值 |
| `financial-modeling` | `.agents/skills` | 活動 | 三表財務模型 |
| `investment-memo` | `.agents/skills` | 活動 | 投資備忘錄 |

- **不另開發**：以上 9 個 child 全部既有本機技能；quant-router 不新建重複領域技能。

## 3. 功能集合（Function Set）

量化家族功能模組映射到 child：

1. **交易／策略／風控** — `quant-risk-bt`（策略／回測／Kelly／部位／回撤／walk-forward；原 quant-algo-auto 交易面整合於此）。
2. **頻道選題** — `quant-channel`（支柱／12 週日曆／SEO／KPI；通用影片製作 → `yt-vid`）。
3. **視覺化** — `quant-viz`（K 線／技術指標／mindmap）。
4. **股票分析** — `stock-analysis`（個股基本＋技術）→ `stock-market`（主題／ETF／期權／心法）。
5. **加密貨幣** — `crypto-report`（tokenomics／on-chain）。
6. **估值／財報** — `dcf-valuation`（DCF）→ `financial-modeling`（三表）。
7. **投資備忘錄** — `investment-memo`（thesis／risks／recommendation）。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 quant 家族盤點對齊（9 child goal 分群）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突）。
4. **Verify** — allow-list SSOT 同步（quant-router 納入）+ hook 目標存在性驗證（9/9）。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-family 索引同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `quantum-xxx` | `quantum-router`（parent） | 量子計算／QKD／PQC（與量化金融不同 domain） |
| `viz-xxx` | `viz-router`（parent）→ `mindmap-viz` | 技術分析圖／mindmap 視覺化 |
| `sci-xxx` | `sci-router`（parent）→ `sci-sediment` | 研究驗證／成果沉澱 |
| `skill-family` | `skill-family`（parent router，unified entry） | 跨家族路由總入口 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構 quant 家族（9 child goal 分群）；明確 parent/child、need-based predicate、children 邊界語意、跨家族父節點表、E0-E3 進化棘輪。
- 1.0.1 — 2026-11-24：`quant-algo-auto` 拆解 deprecated → 交易面整合進既有 `quant-risk-bt`（三資源位元組相同）、頻道選題新建 `quant-channel`（12 週 content plan 遷入）、通用影片製作委托 `yt-vid`；goal→hook 表與 child 盤點同步，hook 目標仍全數存在。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：quant-router 納入改 allow-list 後同步 chain-skill / skill-family 索引。
- 不另開發：child 除 2026-11-24 新建 `quant-channel`（承接 quant-algo-auto 唯一未覆蓋的頻道選題層）外，其餘皆既有本機技能。
- `quant-algo-auto` DEPRECATED（replaced_by: quant-risk-bt + quant-channel + yt-vid），保留供追溯，不為現行 hook 目標。
