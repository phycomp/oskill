"""2×2 對照視圖：正確呈現 K_max 與 cross-branch 兩個旋鈕的分離對照。"""

from __future__ import annotations

import streamlit as st


def render_contrasts(data: dict) -> None:
    d = (data.get("exp") or {}).get("design_2x2")
    if not d:
        st.warning("design-2x2.json 缺漏（MISSING）。")
        return

    st.info(d.get("note") or "")
    st.subheader("條件")
    conditions = d.get("conditions") or []
    st.dataframe(conditions, width="stretch") if conditions else st.warning(
        "條件缺漏。"
    )

    st.subheader("對照（隔離項）")
    contrasts = d.get("contrasts") or {}
    rows = [
        {
            "對照": name,
            "from": spec.get("from"),
            "to": spec.get("to"),
            "隔離": spec.get("isolates"),
        }
        for name, spec in contrasts.items()
    ]
    st.dataframe(rows, width="stretch") if rows else st.warning("對照缺漏。")

    st.caption(
        "A→B／C→D 隔離 K_max；A→C／B→D 隔離 cross-branch；"
        "C→B 雙旋鈕同時變動（confounded，不可歸因）。"
    )

    errata = d.get("errata") or {}
    if errata:
        st.subheader("Errata")
        st.json(errata)

    st.subheader("結果")
    results = d.get("results") or {}
    if results:
        st.json(results)
    else:
        st.warning("results 為空（無 endpoint，不填數字）——如實保留。")
