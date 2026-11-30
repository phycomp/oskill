"""SkillEvolve-SG 展示工具的視圖模組（SSOT：單一入口 app.py + src/views/*）。"""

import streamlit as st

from .contrasts import render_contrasts
from .discipline import render_discipline
from .graph import render_graph
from .overview import render_overview
from .results import render_results

__all__ = [
    "render_errors",
    "render_overview",
    "render_graph",
    "render_contrasts",
    "render_results",
    "render_discipline",
]


def render_errors(errors: list[str]) -> None:
    """缺檔／不可讀時直接呈現（不折疊、不編造）。"""
    if not errors:
        return
    st.warning(
        f"資料層回報 {len(errors)} 項缺漏或不可讀；缺值一律顯示 MISSING，不補造數字。"
    )
    st.text("\n".join(f"• {e}" for e in errors))
