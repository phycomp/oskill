"""大學演示工具 — sidebar 與內容渲染。

規則見 ~/.opencode/skills/toolkit-viz/SKILL.md「Streamlit 規則（SSOT）」：
B.1 單選一律 st.radio（禁 selectbox）；B.2 直接呈現不折疊；
B.3 禁 use_container_width；C sidebar 選取、render 只渲染選定內容；
A.3 同源快照驅動，缺來源顯示 errors/降級，不編造內容。
"""

from __future__ import annotations

from src.data import Doc, read_doc, split_sections

SIDEBAR_KEY = "da_xue_topic"

# 版本用語提示是工具導覽，不是蒸餾內容；逐字引證一律回讀 大學_蒸餾/。
VERSION_NOTE = (
    "版本用語分開處理，不混講：朱子章句本作「新民」並有補傳；"
    "古本作「親民」且無補傳；《大學證釋》作「親親」、無補傳，"
    "以「五辟」「聽訟無訟」另解。逐字引證請回讀來源檔。"
)


def _format_option(doc: Doc | None) -> str:
    return "（無來源）" if doc is None else doc.label


def da_xue_sidebar(docs: list[Doc]):
    """回傳選中的 Doc；無來源時回傳 None。選項完全由同源文件清單決定。"""
    import streamlit as st

    options: list[Doc | None] = list(docs) or [None]
    return st.sidebar.radio(
        "子主題",
        options=options,
        format_func=_format_option,
        horizontal=True,
        key=SIDEBAR_KEY,
    )


def render_da_xue(selected: Doc | None, docs: list[Doc], errors: list[str]) -> None:
    """只渲染選定的來源檔；錯誤如實呈现，缺來源時降級不編造。"""
    import streamlit as st

    for message in errors:
        st.error(message)

    if not docs or selected is None:
        st.warning("尚無可呈現的蒸餾來源；請確認 大學_蒸餾/ 與本工具同層。")
        return

    content = read_doc(selected.path)
    if not content:
        st.error(f"讀取失敗：{selected.path.name}")
        return

    st.title(selected.title)
    st.caption(f"來源：{selected.path.name}")

    if selected.path.stem.startswith("00_"):
        st.info(VERSION_NOTE)

    preamble, sections = split_sections(content)
    if preamble:
        st.markdown(preamble)
    for _title, body in sections:
        st.markdown(body)
