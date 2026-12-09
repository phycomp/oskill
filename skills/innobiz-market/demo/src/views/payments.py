import time

import streamlit as st

from src.payments import PROVIDERS, create_checkout, payment_env, provider_status


def render_payments(base_url: str = "http://localhost:8512"):
    """金流結帳 demo:四家轉接層;憑證只從環境變數讀取。"""
    st.subheader("💳 金流結帳")
    st.caption(f"環境:{payment_env()}(PAYMENT_ENV=sandbox 可切測試端點)· 憑證只從環境變數讀取,不顯示值")

    status = provider_status()
    cols = st.columns(len(status))
    for col, row in zip(cols, status):
        with col:
            st.markdown(f"**{row['name']}**")
            if row["configured"]:
                st.success("已設定")
            else:
                missing = [k for k, ok in row["env_vars"].items() if not ok]
                st.warning("未設定 → mock 流程")
                st.caption("缺:" + "、".join(missing))

    provider = st.sidebar.radio("金流服務", [p.name for p in PROVIDERS], key="pay_provider")

    left, right = st.columns([3, 7])
    with left:
        item = st.text_input("商品名稱", "Model Mall 3D 模型授權")
        amount = st.number_input("金額(TWD)", min_value=1, value=990, step=1)
        order_id = st.text_input("訂單編號", f"MM{int(time.time())}")
        go = st.button("建立結帳單")
    with right:
        if go:
            pid = next(p.id for p in PROVIDERS if p.name == provider)
            try:
                res = create_checkout(pid, item, int(amount), order_id, base_url)
            except Exception as exc:  # 金流商/網路錯誤如實顯示,不編造成功
                st.error(f"建立失敗:{exc}")
                return
            if res["mode"] == "mock":
                st.warning("此金流未設定憑證 → mock 流程(不會產生真實交易)。設定環境變數後即走正式流程。")
                for step in res["flow"]:
                    st.markdown(f"- {step}")
            else:
                st.success(f"已建立結帳單:{res['order_id']}")
                if res.get("url"):
                    st.link_button("前往付款頁", res["url"], width="content")
                if res.get("form"):
                    st.markdown(f"表單 POST 至 `{res['post_url']}`:")
                    st.json(res["form"])
        else:
            st.info("選擇金流服務、填寫商品與金額後,按「建立結帳單」。")
