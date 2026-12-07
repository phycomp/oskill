"""大學演示工具 — 單一入口。

規則見 ~/.opencode/skills/toolkit-viz/SKILL.md「Streamlit 規則（SSOT）」：
A.1 單一入口 app.py + src/data.py + src/views/*（禁 pages/ 與 st.navigation）；
A.2 st.set_page_config 只在此檔呼叫一次；A.4 路徑由本檔相對推導。
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st

from src.data import load_docs
from src.views.da_xue import da_xue_sidebar, render_da_xue

st.set_page_config(page_title="大學演示工具", layout="wide")

docs, errors = load_docs()

with st.sidebar:
    st.title("大學演示工具")
    st.caption("讀書會蒸餾成果 — 13 份")
    selected = da_xue_sidebar(docs)
    st.divider()
    st.caption(f"來源檔數：{len(docs)}")

render_da_xue(selected, docs, errors)
