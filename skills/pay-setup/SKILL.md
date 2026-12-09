---
name: pay-setup
version: 1.0.0
description: >
  Use when 要設定、驗證或除錯 Stripe 金流:取得 sk_test/sk_live Secret key、安全寫入
  .env(隱藏輸入、600、gitignore)、建立 Checkout Session、webhook 驗簽與交付骨架、
  測試卡與常見錯誤。Triggers: 設定金流、金流設定、stripe、Stripe、STRIPE_SECRET_KEY、
  Checkout Session、checkout、webhook 驗簽、stripe webhook、測試卡、sk_test、sk_live、
  pay-setup.
---

# Pay Setup — Stripe 金流設定與驗證

金流的憑證設定 SOP:**金鑰只進 `.env`/環境變數,永不進對話、repo、日誌**。

## 定位

- 本技能管「設定與驗證」;多金流商轉接層的實作範例在 `innobiz-market` 的 demo(`~/oskill/skills/innobiz-market/demo/`,含 Stripe/ECPay/NewebPay/LINE Pay 與 `金流設定指南.md`)。
- 任何步驟都**不要向使用者索取金鑰值**;引導使用者自己在終端機輸入。

## Prerequisites

- Stripe 帳號(https://dashboard.stripe.com/register)
- 專案已決定金鑰存放位置:`<project>/.env`(已列入 `.gitignore`)或環境變數

## 步驟 1:取得金鑰

1. Dashboard → **Developers → API keys**。
2. **Test mode** 開關:開 → `sk_test_...`;關 → `sk_live_...`。
3. Secret key 按 **Reveal** 複製(**不是** Publishable key `pk_...`)。

> Stripe API 端點不分測試/正式,行為由金鑰決定;`sk_test_` 不會產生真實扣款。

## 步驟 2:安全寫入

用 `scripts/set-secret.sh`(隱藏輸入、600 權限、不進 shell 歷史):

```bash
cd <project>
bash scripts/set-secret.sh STRIPE_SECRET_KEY
```

或手動:

```bash
cd <project>
touch .env && chmod 600 .env
grep -v '^STRIPE_SECRET_KEY=' .env > .env.tmp || true
read -rsp "STRIPE_SECRET_KEY: " v; echo
printf 'STRIPE_SECRET_KEY=%s\n' "$v" >> .env.tmp && mv .env.tmp .env
unset v
grep -qxF '.env' .gitignore || echo '.env' >> .gitignore
```

規則:`.env` 權限 600、必須 gitignore、已存在的環境變數優先於 `.env`。

## 步驟 3:驗證 Checkout

```python
import os, stripe
stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

sess = stripe.checkout.Session.create(
    mode="payment",
    line_items=[{
        "price_data": {
            "currency": "twd",                    # TWD 為零小數幣別
            "product_data": {"name": "商品名稱"},
            "unit_amount": 990,                   # 即 TWD 990,不要 ×100
        },
        "quantity": 1,
    }],
    success_url="http://localhost:8512/?paid=1",
    cancel_url="http://localhost:8512/?canceled=1",
    metadata={"order_id": "MM001"},
)
print(sess.url)
```

- 需 `uv pip install stripe`。
- 開啟 `sess.url`,用測試卡付款。

## 步驟 4:Webhook 驗簽與交付骨架

只在伺服器端處理;先驗簽,再交付,且交付要冪等。

```python
import os, stripe

def handle_webhook(payload: bytes, sig_header: str):
    event = stripe.Webhook.construct_event(payload, sig_header, os.environ["STRIPE_WEBHOOK_SECRET"])
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order_id = session["metadata"]["order_id"]
        # 1) 記帳(已處理過的 order_id 直接 return)
        # 2) 交付(授權/下載連結)
    return 200
```

- 本機測試:`stripe listen --forward-to localhost:<port>/stripe/webhook`(需 Stripe CLI),它會印出 `STRIPE_WEBHOOK_SECRET`(`whsec_...`)。
- 正式:Dashboard → Developers → Webhooks → 新增端點 → 取 `whsec_...`。

## 測試卡

| 卡號 | 行為 |
|---|---|
| `4242 4242 4242 4242` | 成功 |
| `4000 0025 0000 3155` | 需 3D Secure |
| `4000 0000 0000 9995` | 餘額不足(拒付) |

任意未來日期、任意 3 位 CVC。

## 常見錯誤

| 症狀 | 原因/解法 |
|---|---|
| 401 Invalid API Key | 貼到 Publishable key(`pk_`)?金鑰過期?確認是 `sk_` |
| 金額多了一位 | TWD 是零小數幣別,`unit_amount` 就是整數元 |
| webhook 驗簽失敗 | `whsec_` 錯、payload 被框架改寫(要取原始 bytes) |
| `.env` 讀不到 | 變數已存在空值(環境變數優先於 `.env`)、權限或路徑錯 |
| 測試扣款但顯示正式? | Test mode 開關與金鑰前綴要一致(`sk_test_` ↔ 測試卡) |

## 安全鐵律

1. 金鑰不進對話、repo、日誌、截圖;只顯示「已設定/未設定」。
2. 不把 `sk_live_` 放到本機 demo;正式金鑰只放伺服器環境。
3. `.env` 600 + gitignore;外洩即到 Dashboard 撤銷並輪替。
