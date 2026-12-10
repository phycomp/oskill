---
name: pay-integration
description: >
  Use when configuring multiple payment gateways (Stripe, LINE Pay, GreTai/ECPay) on this Arch Linux machine,
  especially within the `innobiz-market` demo. Covers obtaining credentials, setting .env, verifying checkout,
  and known pitfalls for each service. Triggers: 設定金流、Stripe、LINE Pay、ECPay、綠界、NewebPay、pay-integration、
  金流設定、Stripe 金鑰、LINE Pay Channel Secret、ECPay MerchantID、HashKey、HashIV。

---

# Pay Integration — Stripe / LINE Pay / GreTai (ECPay)

整合 Stripe、LINE Pay 與 GreTai (ECPay) 三個主要金流服務的設定與驗證流程。
本技能僅記載「設定與驗證」步驟，不實作實際交易程式碼（實作範例見 `innobiz-market` demo
與 `pay-setup` 技能）。

## 1. 概覽

| 服務 | 憑證項目 | 環境變數前綴 | 備註 |
|---|---|---|---|
| **Stripe** | `Secret key` (`sk_test_...` / `sk_live_...`) | `STRIPE_SECRET_KEY` | API 端點不分測試/正式，由金鑰決定 |
| **LINE Pay** | `Channel ID`、`Channel Secret` | `LINEPAY_CHANNEL_ID` / `LINEPAY_CHANNEL_SECRET` | 沙盒端點：`sandbox-api-pay.line.me` |
| **GreTai (ECPay)** | `MerchantID`、`HashKey`、`HashIV` | `ECPAY_MERCHANT_ID` / `ECPAY_HASH_KEY` / `ECPAY_HASH_IV` | `HashKey` 32 字元、`HashIV` 16 字元 |

> **金鑰原則**：所有憑證只放 `demo/.env`（已列入 `.gitignore`）或環境變數，**永不**進程式碼、日誌或對話。

## 2. 共通三步

| 步驟 | 說明 |
|---|---|
| **1. 申請與取得憑證** | 至各服務商家後台註冊/申請，依服務取得對應憑證 |
| **2. 填入 .env** | `cd ~/oskill/skills/innobiz-market/demo && cp .env.example .env && chmod 600 .env` |
| **3. 驗證** | 重新整理 http://localhost:8512 → 該服務卡片顯示「已設定」→ 按「建立結帳單」 |

> `PAYMENT_ENV=production` 為預設；`sandbox` 會切到各服務的測試端點。

## 3. 詳細說明

### 3.1 Stripe

| 項目 | 說明 |
|---|---|
| 註冊 | https://dashboard.stripe.com/register |
| 憑證 | Dashboard → **Developers → API keys** → **Secret key** (`sk_test_...` 測試，`sk_live_...` 正式) |
| .env | `STRIPE_SECRET_KEY=sk_test_...` |
| 驗證 | 建立結帳單 → 應出現 Stripe Checkout 付款連結；用測試卡 `4242 4242 4242 4242` 完成 |
| 正式上線 | 換 `sk_live_...`，並在 Dashboard 設定 webhook(`checkout.session.completed`)→ 伺服器端驗簽後交付 |
| 常見錯誤 | 401（用 Secret key 而非 Publishable key）、金額多一位(TWD 零小數幣別) |

### 3.2 GreTai (ECPay)

| 項目 | 說明 |
|---|---|
| 註冊 | https://www.ecpay.com.tw/ → 廠商後台 https://vendor.ecpay.com.tw/ |
| 憑證 | 廠商後台 → **系統開發管理 → 介接資訊** → 三個值：`MerchantID`、`HashKey`、`HashIV` |
| .env | `ECPAY_MERCHANT_ID=...`<br>`ECPAY_HASH_KEY=...` (32 字元)<br>`ECPAY_HASH_IV=...` (16 字元) |
| 驗證 | 建立結帳單 → 顯示送往 `AioCheckOut/V5` 的表單；POST 到綠界頁面即見付畫面 |
| 技術文件 | https://developers.ecpay.com.tw/ (AIO 幕前支付) |
| 常見錯誤 | CheckMacValue 驗證失敗（HashKey/HashIV 錯）或送出參數與簽章不一致 |

### 3.3 LINE Pay

| 項目 | 說明 |
|---|---|
| 註冊 | https://pay.line.me/portal/tw/auth/login → LINE Pay Merchant Center |
| 憑證 | 建立 Channel → 取得 `Channel ID`、`Channel Secret` |
| .env | `LINEPAY_CHANNEL_ID=...`<br>`LINEPAY_CHANNEL_SECRET=...` |
| 驗證 | 建立結帳單 → 顯示 LINE Pay 付款頁 URL 與回傳碼(`returnCode` 需為 `0000`) |
| 技術文件 | https://developers-tw.line.me/ (LINE Pay API v3) |
| 沙盒 | `PAYMENT_ENV=sandbox` (`sandbox-api-pay.line.me`) |
| 常見錯誤 | Channel Secret 錯；簽章 = base64(HMAC-SHA256(secret, secret+uri+body)) |

## 4. 環境變數檢查

> **規則**：金流串接預設即為 production（未特別設定 `PAYMENT_ENV=sandbox` 者，預設使用各服務的真實環境端點）。

```bash
cd ~/oskill/skills/innobiz-market/demo
cat .env
# 應包含下列變數(視已設定服務而定)：
# STRIPE_SECRET_KEY=
# ECPAY_MERCHANT_ID=
# ECPAY_HASH_KEY=
# ECPAY_HASH_IV=
# LINEPAY_CHANNEL_ID=
# LINEPAY_CHANNEL_SECRET=
# PAYMENT_ENV=production
```

## 5. 正式交易的附加需求(本 demo 尚未包含)

- 伺服器端 **webhook/notify 驗簽**(ECPay `CheckMacValue`、NewebPay `TradeSha`、Stripe 簽章、LINE Pay confirm)。
- 對外可達的 `ReturnURL`(本機可用 `assign-box` 的隧道方法:`ssh -R 80:localhost:8512 nokey@localhost.run`)。
- 訂單資料庫、交付(授權/下載連結)、退款與對帳。

## Version Log

- 1.1.0 — 2026-12-10：補充規則「金流串接預設即為 production」（未特別設定 `PAYMENT_ENV=sandbox` 者，預設使用各服務的真實環境端點）；`pay-integration` v1.1.0 同步技能前置說明與 `.env` 範本編製說明。
- 1.0.0 — 2026-12-10：初始建立。來源為 `pay-setup` 與 `innobiz-market/demo/金流設定指南.md` 之綜合。
