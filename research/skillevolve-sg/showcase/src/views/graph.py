"""圖譜視圖：過濾 graphify 整包匯入噪音，聚焦論文成果節點。"""

from __future__ import annotations

import streamlit as st

# 只呈現與論文成果直接相關的 kind；graphify 整包節點（519）與 symbol 噪音不進主視圖。
FOCUS_KINDS = {"paper", "component", "module", "experiment"}


def render_graph(data: dict) -> None:
    merged = data.get("merged_graph") or {}
    nodes = merged.get("nodes") or []
    edges = merged.get("edges") or []

    focus = [n for n in nodes if n.get("kind") in FOCUS_KINDS]
    focus_ids = {n.get("id") for n in focus}
    focus_edges = [
        e
        for e in edges
        if e.get("source") in focus_ids and e.get("target") in focus_ids
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("焦點節點", len(focus))
    c2.metric("焦點邊", len(focus_edges))
    c3.metric(
        "已過濾 graphify 噪音", sum(1 for n in nodes if n.get("kind") == "graphify")
    )
    st.caption("計數由圖資料即時算出；noise 已排除，避免掩蓋論文成果。")

    st.subheader("節點")
    st.dataframe(
        [
            {k: n.get(k) for k in ("id", "label", "kind", "group", "source")}
            for n in focus
        ],
        width="stretch",
    )

    st.subheader("邊")
    st.dataframe(focus_edges, width="stretch")

    st.subheader("模組地圖（Mermaid）")
    html_path = data.get("module_html_path")
    if html_path:
        try:
            st.iframe(html_path, height=560)
        except OSError:
            st.warning("module_map.html 不可讀。")
    else:
        st.warning("module_map.html 缺漏（MISSING）。")
