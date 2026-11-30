"""總覽視圖：論文定位、scope label、雙軌設計與六大路由層。"""

from __future__ import annotations

import streamlit as st


def render_overview(data: dict) -> None:
    paper = data.get("paper") or {}
    st.title(paper.get("title") or "（未讀到論文標題）")

    scope = paper.get("scope") or ""
    if scope:
        st.info(f"**Scope label：** {scope}")
    else:
        st.warning("Scope label 缺漏（MISSING），不自行補寫。")

    st.caption(
        "dual-track：Track 1 為安全 gate／跨域重用／契約合成；"
        "Track 2 為自適應跳數（AHME）與快／慢迴圈。"
    )

    st.subheader("元件狀態")
    components = paper.get("components") or []
    if components:
        st.dataframe(components, width="stretch")
    else:
        st.warning("元件表缺漏（MISSING）。")

    trans = (data.get("exp") or {}).get("transfer_distill") or {}
    layers = trans.get("layer_semantics") or {}
    st.subheader("六層路由 s / ψ / σ / α / π / ε")
    if layers:
        for layer, desc in layers.items():
            st.markdown(f"- `{layer}`：{desc if isinstance(desc, str) else str(desc)}")
    else:
        st.warning("六層語意缺漏（MISSING）。")

    st.subheader("Phase 2 狀態")
    if paper.get("has_phase2_roadmap"):
        st.warning(
            "Phase 2 僅有設計（specified），未執行（not executed）；不得引用為結果。"
        )
    else:
        st.info("未讀到 Phase 2 roadmap（MISSING 或檔案缺漏）。")
