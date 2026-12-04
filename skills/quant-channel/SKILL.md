---
name: quant-channel
description: >
  量化／金融頻道經營的 quant 特化 child skill：內容支柱、12 週選題日曆、SEO 標題與標籤、量化頻道 KPI 與差異化定位。Use when the user asks for quant/finance YouTube channel strategy — content pillars, 12-week topic calendar, video topic selection, SEO titles, channel KPIs, or quant channel differentiation. 當使用者要求量化/金融頻道經營、選題日曆、SEO 標題或頻道 KPI 定位時使用。
version: "1.0.0"
user-invocable: true
---

# Quant Channel — 量化／金融頻道經營（quant 特化 child）

> 2026-11-24 由 `quant-algo-auto` 拆解整合而成。`quant-algo-auto` 的 Trading Assistance 已 100% 重複於 `quant-risk-bt`（`backtest-checklist.md`／`risk-rules.md`／`strategy_template.py` 三位元組完全相同），通用影片製作已由 `yt-vid` 覆蓋；本 skill 只承接**唯一未被覆蓋的 quant 特化頻道選題與經營**。parent = `quant-router`；通用影片產出 hook `yt-vid`；策略/風控內容準確性 hook `quant-risk-bt`。

## 1. Parent / Hook（need-based predicate）

- **parent**：`quant-router`（量化／投資家族單一入口；goal→hook）。
- 命中 quant 頻道經營/選題 → 載本 skill，產出**選題層**決策（支柱、日曆、SEO、KPI）。
- 需要實際影片腳本/分鏡/剪輯/發布 → hook `yt-vid`（通用影片製作，owned by yt-vid）。
- 影片涉及策略邏輯/回測/風控的技術正確性 → hook `quant-risk-bt`。
- **不 inline** child 步驟：本 skill 只做「選題→hook」，影片製作與風控由 child 自行 owning。

## 2. Content Pillars（量化頻道四大支柱）

1. **Backtesting & Validation** — walk-forward optimization、overfitting、Monte Carlo、out-of-sample。
2. **Strategy Implementation** — vectorbt、Freqtrade、Pine Script、QuantConnect/LEAN、Python。
3. **Risk & Position Sizing** — Kelly criterion、max drawdown、VaR、position sizing、correlation。
4. **Market Microstructure & Factors** — slippage、transaction costs、factor investing、volatility risk premium。

## 3. 12-Week Content Plan（唯一獨有資產）

- 模板：`references/content-plan.md`（由 `quant-algo-auto` 遷入；四支柱按週輪替 + 目標關鍵字 + code demo 欄）。
- 選題由支柱驅動，不凭靈感；每週 1 支、約 10 分鐘。

## 4. SEO 標題與標籤（quant 特化）

- 標題公式：`[Concept] + [Tool] + [Promise/Result]`
  - "Walk-Forward Optimization: Validate your strategy with Python"
  - "Kelly Criterion in algorithmic trading: from formula to code"
  - "Freqtrade tutorial: run your first strategy in 10 minutes"
- 標籤（5–8）：`quantitative trading`、`algorithmic trading`、`Python`、`backtesting`、`Freqtrade`、`vectorbt`、`Kelly Criterion`、`automated trading`。
- 通用影片 SEO/發布細節由 `yt-vid` owning，本 skill 只給 quant 關鍵字與選題角度。

## 5. KPI 與差異化定位

- **KPI（每 4 週回顧）**：CTR > 5%；AVD > 50%（10 分鐘 → 5+ 分鐘）；訂閱轉換 > 2%；留言率 > 1%。
- **差異化**：研究衛生（強調「如何驗證」非「買什麼」）、可重現程式碼（每支片連結 GitHub repo）、中文市場先發、誠實呈現滑點/手續費/過擬合。

## 6. Guardrails

1. 不把回測報酬呈現為保證未來績效。
2. 一律揭露限制（overfitting、survivorship bias、look-ahead）。
3. 不推薦特定證券作為投資建議；影片內容附風險免責聲明。
4. 選題涉及的策略/風控數值正確性以 `quant-risk-bt` 為準，本 skill 不自行判定。

## 7. 閉環六階段（chain-skill 風格）

1. **Plan** — quant-router goal→hook 明確本 skill 只承接頻道選題層。
2. **Code** — 本 SKILL.md + `references/content-plan.md`（既有資產遷入，不重造）。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（hook 邊界無衝突）。
4. **Verify** — allow-list SSOT 同步 + hook 目標存在性（quant-router / yt-vid / quant-risk-bt）。
5. **Review** — native whole-branch review（no worker mechanism）。
6. **Close** — Version Log + quant-router goal→hook + chain-skill Inventory + skill-family 索引同步。

## 8. Evolution — darwin-skill 進化規則（E0–E3 + 棘輪）

- **E0 體檢** `darwin.py check`；**E1 讀評** 9 維 rubric；**E2 實跑** 盲評 keep/revert；**E3 真機** 真實環境驗證。
- **棘輪**：只保留 E2 實測有增益的編輯；rubric 僅診斷排序，不決定去留。

## Version Log
- 1.0.0 — 2026-11-24：由 `quant-algo-auto` 拆解建立。承接唯一未被既有技能覆蓋的 quant 特化頻道選題（12 週 content plan + 支柱 + SEO + KPI）；交易面整合進 `quant-risk-bt`，通用影片製作委托 `yt-vid`。

## Notes
- parent：`quant-router`；hook：`yt-vid`（影片製作）、`quant-risk-bt`（策略/風控正確性）。
- 所有回覆／文件使用繁體中文（正體中文）。
- no worker mechanism（native 執行）。
