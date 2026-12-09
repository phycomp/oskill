---
name: innobiz-market
description: 蒸餾「創新商業模式與行銷渠道」主題：AI 寫作/內容工具定價分層、社群自動化發布通路（Meta Graph API/RPA/排程工具）、AI Agent 產品化與 AaaS 變現、企業/B2B/B2G 合作與第三方背書通路、3D 模型市集通路與分潤、創客社群與廠商聯盟合作。Use when user asks about 創新商業模式, 行銷渠道, marketing channels, AI SaaS pricing, social media automation, Meta Graph API publishing, agent monetization, B2B GTM, 產學合作通路, 第三方量測背書, 護城河, moat, 競爭壁壘, defensibility, 3D 模型通路, 3D marketplace, Sketchfab, Fab, CGTrader, TurboSquid, Cults3D, MyMiniFactory, 模型分潤, 創客, maker, makerspace, Fablab, affiliate, 聯盟行銷, 創作者計畫, or topic-distill outputs from /home/josh/三目錄/10_軟體與工具鏈/.
version: 1.4.0
allowed-tools: Read, Grep, Glob
---

# Innovative Business Marketing — 創新商業模式與行銷渠道

本技能由 `topic-distill`（S1-S5）從 `/home/josh/三目錄/10_軟體與工具鏈/` 蒸餾產出，聚焦 AI 產品情境下的商業模式與行銷通路。蒸餾檔為路由與摘要，定量數字、合約條款、API 權限須回讀原始來源或官方文件。

## 快速路由

| 需求 | 讀這份 |
|------|--------|
| 子主題地圖、來源映射、跨主題結論 | `references/00_主題總覽.md` |
| AI 寫作/SEO/行銷/電商工具定價分層與變現設計 | `references/01_AI內容與寫作工具的商業模式.md` |
| Meta Graph API、RPA、自動化排程等社群發布通路 | `references/02_社群自動化與行銷渠道.md` |
| Agent 技能化、AaaS、usage/outcome/hybrid 定價 | `references/03_AI代理人產品化與創新服務模式.md` |
| 產學合作、第三方量測背書、IP/驗收的 B2B 通路 | `references/04_企業導入與B2B合作通路.md` |
| 3D 模型市集通路、分潤費率、訂閱與企業授權 | `references/05_3D模型通路商業模式.md` |
| 創客社群/空間、廠商聯盟、代理與教育合作方案 | `references/06_創客通路與合作方案.md` |

## 使用須知（鐵律）

1. **溯源**：價格、權限、ARR、市場規模等數字回查原始檔/官方頁；本技能不把媒體估算當實績。
2. **合規**：社群自動化預設以官方 API + 權限審核為合規路線；RPA/UI 自動化需評估平台條款風險。
3. **爭議標註**：未經官方確認的數字或政策變動須標註檢索日期與來源性質。
4. **名稱校正**：來源目錄中 `Procuct Application and description(20260722).pptx` 依使用者指示記為 **Product Application PPTX**；該檔可抽取文字極少，未作核心證據。
5. **護城河檢核**：分析商業模式或行銷通路時，必須辨識護城河/競爭壁壘來源（資料飛輪、規模經濟、網路效應、切換成本、品牌信任、合規牌照、工作流嵌入、通路獨占等），並評估其可持續性與被侵蝕風險；無證據支撐時標註為「假說」，不得當定論。

## 來源範圍

- 主來源：`MoltBot工作原理.docx`（AI 寫作生態、FB 自動發佈技能設計）
- 輔來源：`Clawdbot 家庭版实现.docx`、`亞大AI算力平台.docx`、`AI寶萊*.docx`、`AI平台開發建置規劃書.docx`
- 弱關聯/排除：`0相關佈署.md`（ROS 訂閱誤中）、`Product Application PPTX`（文字抽取少）、`智能代理人.odp`、`作視頻.odp`
- 網路充實檢索日：2026-11-25（見各子主題「網路充實」段）

## 演示工具

- Streamlit 展示 app:`~/oskill/skills/innobiz-market/demo/`(`app.py` ＋ `src/data.py` ＋ `src/views/topics.py`,同源讀 `references/`)。
- 虛擬環境預設用 **uv**:
  ```bash
  cd ~/oskill/skills/innobiz-market/demo
  uv venv .venv
  uv pip install --python .venv/bin/python streamlit
  .venv/bin/streamlit run app.py
  ```
- 驗證:`py_compile`、`AppTest`(7 個子主題、可切換)、`/_stcore/health` 回 `ok`。
- 架構符合 toolkit-viz 的 Streamlit SSOT:單一入口、無 `pages/`、單選用 `st.radio`、sidebar 列子主題。

### 金流結帳(四家轉接層)

- 模式切換:sidebar `st.radio`「知識庫 / 金流結帳」。
- 支援服務:`Stripe`、`綠界 ECPay`、`藍新 NewebPay`、`LINE Pay`(`src/payments.py` 統一介面 `create_checkout()`)。
- 憑證**只從環境變數**讀取(範例見 `demo/.env.example`;`demo/.env` 會自動載入且已列入 `.gitignore`):`STRIPE_SECRET_KEY`、`ECPAY_MERCHANT_ID/HASH_KEY/HASH_IV`、`NEWEBPAY_*`、`LINEPAY_CHANNEL_ID/CHANNEL_SECRET`;`PAYMENT_ENV=sandbox` 切測試端點,預設 `production`。
- 四家逐一引導設定(申請→取憑證→填 `.env`→驗證)與常見錯誤:見 `demo/金流設定指南.md`。
- 未設定憑證 → mock 流程(顯示步驟,不產生真實交易);已設定 → 建立真實結帳單(Stripe/LINE Pay 回付款 URL;ECPay/NewebPay 回 POST 表單)。
- **安全鐵律**:任何金鑰不得寫入檔案、日誌或對話;UI 只顯示「已設定/未設定」與變數名稱。
- 注意:正式交易前仍須在伺服器端完成 webhook 驗簽與交付邏輯(ECPay `CheckMacValue`、NewebPay `TradeSha`、Stripe 簽章、LINE Pay confirm),本 demo 只做建立結帳單這一段。

## 與其他技能的關係

- `topic-distill`：本技能的產製流程來源。
- `innobiz-quantum`：量子/演算法/物理特化 sibling（QCaaS 定價、次系統與 HaaS、傳輸線產學驗證、低溫供應鏈、PQC/QKD、模擬量測服務化）；護城河檢核規則兩技能共用。
- `marketing-ideas` / `content-strategy` / `social`：若要把本主題轉為實際行銷方案，可接續這些技能。
- `cold-email` / `revops` / `sales-enablement`：B2B 通路與外展執行可接續。

## 版本

- 1.0.2（2026-11-25）：新增鐵律第 5 條「護城河檢核」（尋找護城河/競爭壁壘機制）；description 補充 moat/defensibility 觸發詞。
- 1.4.0（2026-12-09）：新增子主題 06「創客通路與合作方案」（創客社群/空間、廠商聯盟、代理與教育合作、七類通路版圖與護城河檢核；網路充實檢索日 2026-12-09）。
- 1.3.1（2026-12-09）：金流引導設定(demo/金流設定指南.md;.env 自動載入且列入 .gitignore;環境變數優先)。
- 1.3.0（2026-12-09）：演示工具新增金流結帳(Stripe／綠界 ECPay／藍新 NewebPay／LINE Pay 四家轉接層;憑證只讀環境變數,未設定時 mock 流程;`PAYMENT_ENV` 預設 production)。
- 1.2.0（2026-12-09）：新增 Streamlit 演示工具(`demo/`,uv 環境;同源讀 references;符合 toolkit-viz SSOT)。
- 1.1.0（2026-12-09）：新增子主題 05「3D 模型通路的商業模式」（市集分潤、訂閱、企業授權、護城河檢核；以 `~/模型商城` 為本機錨點，網路充實檢索日 2026-12-09）。
- 1.0.3（2026-12-09）：路徑更正：`/home/sam/三目錄` → `/home/josh/三目錄`（三目錄已還原至本機 home）。
- 1.0.0（2026-11-25）：初版。由 topic-distill S1-S5 從 `/home/josh/三目錄/10_軟體與工具鏈/` 蒸餾，含 4 個子主題與 2026-11-25 網路充實。
