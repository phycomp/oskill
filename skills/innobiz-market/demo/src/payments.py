"""金流轉接層:Stripe / 綠界 ECPay / 藍新 NewebPay / LINE Pay。

憑證一律從環境變數讀取,不寫入檔案、不記錄、不回顯任何金鑰。
PAYMENT_ENV=sandbox 可切測試端點;預設 production(使用者裁決 2026-12-09)。
未設定憑證的服務回傳 mock 流程(不會產生真實交易)。
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(path: Path):
    """讀 .env(KEY=VALUE)填入 os.environ;已存在的環境變數優先,不覆蓋。"""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v:
            os.environ.setdefault(k, v)


_load_dotenv(Path(__file__).resolve().parents[1] / ".env")


@dataclass(frozen=True)
class Provider:
    id: str
    name: str
    env_vars: tuple


PROVIDERS = (
    Provider("stripe", "Stripe", ("STRIPE_SECRET_KEY",)),
    Provider("ecpay", "綠界 ECPay", ("ECPAY_MERCHANT_ID", "ECPAY_HASH_KEY", "ECPAY_HASH_IV")),
    Provider("newebpay", "藍新 NewebPay", ("NEWEBPAY_MERCHANT_ID", "NEWEBPAY_HASH_KEY", "NEWEBPAY_HASH_IV")),
    Provider("linepay", "LINE Pay", ("LINEPAY_CHANNEL_ID", "LINEPAY_CHANNEL_SECRET")),
)


def payment_env() -> str:
    return os.environ.get("PAYMENT_ENV", "production").strip().lower()


def provider_config(p: Provider):
    vals = {k: os.environ.get(k, "") for k in p.env_vars}
    return vals, all(vals.values())


def provider_status():
    rows = []
    for p in PROVIDERS:
        vals, ok = provider_config(p)
        rows.append({
            "id": p.id,
            "name": p.name,
            "configured": ok,
            "env_vars": {k: bool(v) for k, v in vals.items()},  # 只回報有無,不回傳值
        })
    return rows


def _mock_flow(p: Provider, item: str, amount: int, order_id: str):
    common = [
        f"建立訂單 {order_id}:{item},TWD {amount}",
        "導向金流商的結帳頁(測試或正式)",
        "金流商回呼(webhook/notify)→ 伺服器端驗簽",
        "驗簽通過 → 交付商品(授權/下載連結)",
    ]
    extra = {
        "stripe": "Stripe Checkout Session(hosted 付款頁)",
        "ecpay": "綠界 AIO 幕前支付(CheckMacValue = CMV-SHA256 驗簽)",
        "newebpay": "藍新 MPG 幕前支付(TradeInfo AES-256-CBC + TradeSha)",
        "linepay": "LINE Pay Payments API(HMAC-SHA256 簽章 → confirm)",
    }[p.id]
    return [extra] + common


def create_checkout(provider_id: str, item_name: str, amount_twd: int, order_id: str, base_url: str):
    p = next((x for x in PROVIDERS if x.id == provider_id), None)
    if p is None:
        raise ValueError(f"未知金流服務:{provider_id}")
    vals, ok = provider_config(p)
    if not ok:
        return {
            "mode": "mock",
            "provider": p.id,
            "order_id": order_id,
            "amount": amount_twd,
            "flow": _mock_flow(p, item_name, amount_twd, order_id),
            "missing": [k for k, v in vals.items() if not v],
        }
    fn = {"stripe": _stripe, "ecpay": _ecpay, "newebpay": _newebpay, "linepay": _linepay}[p.id]
    return fn(vals, item_name, amount_twd, order_id, base_url)


# ---------- Stripe(Checkout Session;TWD 為零小數幣別,unit_amount 即整數元) ----------

def _stripe(cfg, item, amount, order_id, base_url):
    import stripe

    stripe.api_key = cfg["STRIPE_SECRET_KEY"]
    sess = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{
            "price_data": {
                "currency": "twd",
                "product_data": {"name": item},
                "unit_amount": amount,
            },
            "quantity": 1,
        }],
        success_url=f"{base_url}/?paid=1&order={order_id}",
        cancel_url=f"{base_url}/?canceled=1&order={order_id}",
        metadata={"order_id": order_id},
    )
    return {"mode": "live", "provider": "stripe", "order_id": order_id, "url": sess.url}


# ---------- 綠界 ECPay AIO ----------

ECPAY_HOSTS = {
    "production": "https://payment.ecpay.com.tw",
    "sandbox": "https://payment-stage.ecpay.com.tw",
}


def _ecpay_cmv(params: dict, hash_key: str, hash_iv: str) -> str:
    items = sorted((k, str(v)) for k, v in params.items() if k != "CheckMacValue")
    raw = "&".join(f"{k}={v}" for k, v in items)
    raw = f"HashKey={hash_key}&{raw}&HashIV={hash_iv}"
    raw = urllib.parse.quote_plus(raw).lower()
    for a, b in (("%2d", "-"), ("%5f", "_"), ("%2e", "."), ("%21", "!"), ("%2a", "*"), ("%28", "("), ("%29", ")")):
        raw = raw.replace(a, b)
    return hashlib.sha256(raw.encode()).hexdigest().upper()


def _ecpay(cfg, item, amount, order_id, base_url):
    host = ECPAY_HOSTS.get(payment_env(), ECPAY_HOSTS["production"])
    params = {
        "MerchantID": cfg["ECPAY_MERCHANT_ID"],
        "MerchantTradeNo": order_id[:20],
        "MerchantTradeDate": time.strftime("%Y/%m/%d %H:%M:%S"),
        "PaymentType": "aio",
        "TotalAmount": str(amount),
        "TradeDesc": "Model Mall",
        "ItemName": item,
        "ReturnURL": f"{base_url}/ecpay/notify",
        "OrderResultURL": f"{base_url}/ecpay/result",
        "ChoosePayment": "ALL",
        "EncryptType": "1",
    }
    params["CheckMacValue"] = _ecpay_cmv(params, cfg["ECPAY_HASH_KEY"], cfg["ECPAY_HASH_IV"])
    return {
        "mode": "live",
        "provider": "ecpay",
        "order_id": order_id,
        "post_url": f"{host}/Cashier/AioCheckOut/V5",
        "form": params,
    }


# ---------- 藍新 NewebPay MPG ----------

NEWEBPAY_HOSTS = {
    "production": "https://core.newebpay.com",
    "sandbox": "https://ccore.newebpay.com",
}


def _aes_cbc_hex(data: bytes, key: str, iv: str) -> str:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    pad = 16 - len(data) % 16
    data = data + bytes([pad]) * pad
    enc = Cipher(algorithms.AES(key.encode()), modes.CBC(iv.encode())).encryptor()
    return (enc.update(data) + enc.finalize()).hex()


def _newebpay(cfg, item, amount, order_id, base_url):
    host = NEWEBPAY_HOSTS.get(payment_env(), NEWEBPAY_HOSTS["production"])
    order = {
        "MerchantOrderNo": order_id[:20],
        "Amt": str(amount),
        "ItemDesc": item,
        "TimeStamp": str(int(time.time())),
        "RespondType": "JSON",
        "Version": "2.0",
        "ReturnURL": f"{base_url}/newebpay/notify",
        "NotifyURL": f"{base_url}/newebpay/notify",
        "ClientBackURL": f"{base_url}/",
    }
    trade_info = _aes_cbc_hex(urllib.parse.urlencode(order).encode(), cfg["NEWEBPAY_HASH_KEY"], cfg["NEWEBPAY_HASH_IV"])
    trade_sha = hashlib.sha256(
        f"HashKey={cfg['NEWEBPAY_HASH_KEY']}&{trade_info}&HashIV={cfg['NEWEBPAY_HASH_IV']}".encode()
    ).hexdigest().upper()
    return {
        "mode": "live",
        "provider": "newebpay",
        "order_id": order_id,
        "post_url": f"{host}/MPG/mpg_gateway",
        "form": {
            "MerchantID": cfg["NEWEBPAY_MERCHANT_ID"],
            "TradeInfo": trade_info,
            "TradeSha": trade_sha,
            "Version": "2.0",
        },
    }


# ---------- LINE Pay ----------

LINEPAY_HOSTS = {
    "production": "https://api-pay.line.me",
    "sandbox": "https://sandbox-api-pay.line.me",
}


def _linepay_headers(cfg, uri: str, body: str):
    secret = cfg["LINEPAY_CHANNEL_SECRET"]
    sig = base64.b64encode(
        hmac.new(secret.encode(), f"{secret}{uri}{body}".encode(), hashlib.sha256).digest()
    ).decode()
    return {
        "Content-Type": "application/json",
        "X-LINE-ChannelId": cfg["LINEPAY_CHANNEL_ID"],
        "X-LINE-Authorization-Nonce": secrets.token_hex(16),
        "X-LINE-Authorization": sig,
    }


def _linepay(cfg, item, amount, order_id, base_url):
    host = LINEPAY_HOSTS.get(payment_env(), LINEPAY_HOSTS["production"])
    uri = "/v3/payments/request"
    body = json.dumps({
        "amount": amount,
        "currency": "TWD",
        "orderId": order_id,
        "packages": [{
            "id": order_id,
            "amount": amount,
            "products": [{"name": item, "quantity": 1, "price": amount}],
        }],
        "redirectUrls": {"confirmUrl": f"{base_url}/linepay/confirm", "cancelUrl": f"{base_url}/"},
    })
    req = urllib.request.Request(
        host + uri, data=body.encode(), headers=_linepay_headers(cfg, uri, body), method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
    info = data.get("info", {})
    return {
        "mode": "live",
        "provider": "linepay",
        "order_id": order_id,
        "url": info.get("paymentUrl", {}).get("web"),
        "return_code": data.get("returnCode"),
    }
