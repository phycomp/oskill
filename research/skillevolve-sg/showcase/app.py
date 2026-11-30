"""SkillEvolve-SG 論文成果展示工具（Streamlit 單一入口）。

所有數字讀自 experiments/*.json、paper/、graphify-out/、showcase/skillevolve_graph.json；
缺檔顯示 MISSING，不 hard-code、不編造。唯讀，不進入也不修改 quantum_website。

執行：
    cd research/skillevolve-sg/showcase
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from src.data import load_all
from src.views import (
    render_contrasts,
    render_discipline,
    render_errors,
    render_graph,
    render_overview,
    render_results,
)

VIEWS = {
    "論文定位與總覽": render_overview,
    "演算法與圖譜": render_graph,
    "2×2 對照設計": render_contrasts,
    "正負結果": render_results,
    "證據紀律": render_discipline,
}


def main() -> None:
    st.set_page_config(page_title="SkillEvolve-SG 成果展示", layout="wide")

    # 每次執行重新讀檔，讓 JSON 更新即時反映（不快取遮蓋變更）。
    data = load_all()

    with st.sidebar:
        st.header("SkillEvolve-SG")
        st.caption("論文成果展示 · 數字同源讀取 · 缺值 MISSING")
        choice = st.radio("視圖", list(VIEWS), index=0)
        st.divider()
        st.caption(
            "本工具唯讀；不連線 LLM、不進 quantum_website、不推送遠端。\n\n"
            "Phase 2 僅有設計（specified），未執行（not executed）。"
        )

    # 缺檔／不可讀一律先如實揭示，不摺疊。
    render_errors(data.get("errors") or [])

    VIEWS[choice](data)


if __name__ == "__main__":
    main()
