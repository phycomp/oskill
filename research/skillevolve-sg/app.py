"""Streamlit 展示頁：讀取 Graphify 沉澱成果並呈現，不修改任何產物。"""

import json
from pathlib import Path

import streamlit as st

DEFAULT_GRAPH_OUT = Path(__file__).resolve().parent / "graphify-out"
FORMULA_NUMBERS = range(17, 24)


def load_showcase_data(graph_out: Path = DEFAULT_GRAPH_OUT) -> dict:
    """從 Graphify 產物讀出展示所需的指標、公式索引與 HTML；缺檔視為空。"""
    graph_out = Path(graph_out)
    graph_path = graph_out / "graph.json"
    analysis_path = graph_out / ".graphify_analysis.json"
    html_path = graph_out / "graph.html"

    raw = json.loads(graph_path.read_text(encoding="utf-8")) if graph_path.exists() else {}
    analysis = (json.loads(analysis_path.read_text(encoding="utf-8"))
                if analysis_path.exists() else {})

    formulas = []
    for node in raw.get("nodes", []):
        label = node.get("label", "")
        for number in FORMULA_NUMBERS:
            if label.startswith(f"公式 ({number})"):
                formulas.append((number, label))
                break
    formulas.sort(key=lambda item: item[0])

    return {
        "nodes": len(raw.get("nodes", [])),
        "edges": len(raw.get("links", [])),
        "hyperedges": len(raw.get("hyperedges", [])),
        "communities": len(analysis.get("communities", {})),
        "formulas": formulas,
        "html": html_path.read_text(encoding="utf-8") if html_path.exists() else "",
        "community_source": ".graphify_analysis.json",
    }


def main() -> None:
    data = load_showcase_data()

    st.title("MetaSkill-Evolve · 沉澱成果")
    st.caption("self-built set / local qwen2.5:3b CPU / 非公開 benchmark / "
               "不可與論文 31B Table 1 比較")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("nodes", str(data["nodes"]))
    c2.metric("edges", str(data["edges"]))
    c3.metric("hyperedges", str(data["hyperedges"]))
    c4.metric("communities", str(data["communities"]))
    st.caption(f"communities 來源：{data['community_source']}")

    st.subheader("O-HME 新增公式 (17)–(23)")
    for number, label in data["formulas"]:
        st.markdown(f"- {label}")
    st.caption("以上七條為 O-HME 於設計文件新增，標為本研究擴充，非論文推導。")

    st.subheader("如實紀錄的負結果")
    st.markdown("目前不能宣稱 O-HME 優於 AHME：首個成功累積 hop 三者相同，"
                "共享統計未節省 hop；40 seeds × 3 generations 的結果如實保留。")

    with st.expander("稽核報告 GRAPH_REPORT.md"):
        report_path = DEFAULT_GRAPH_OUT / "GRAPH_REPORT.md"
        if report_path.exists():
            st.markdown(report_path.read_text(encoding="utf-8"))
        else:
            st.info("GRAPH_REPORT.md 不存在。")

    st.subheader("互動知識圖譜")
    if data["html"]:
        st.iframe(data["html"], height=900)
    else:
        st.info("graph.html 不存在，僅顯示文字章節。")


if __name__ == "__main__":
    main()
