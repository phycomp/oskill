import streamlit as st

from src.data import load_topics


def topics_sidebar():
    """回傳 sidebar 選定的子主題標題(規則:單選一律 radio,不用 selectbox)。"""
    topics, errors = load_topics()
    st.sidebar.title("⚛️ InnoBiz Quantum")
    if errors:
        st.sidebar.error("\n".join(errors))
    if not topics:
        return None
    labels = [t["title"] for t in topics]
    return st.sidebar.radio("子主題", labels, key="topic_sel")


def render_topic(sel):
    """只渲染選定的子主題。"""
    topics, errors = load_topics()
    if errors:
        st.warning("部分來源讀取失敗:" + ";".join(errors))
    if sel is None:
        st.info("沒有可展示的主題。")
        return
    topic = next((t for t in topics if t["title"] == sel), None)
    if topic is None:
        st.error("選定的主題已不存在,請重新選擇。")
        return
    st.caption(f"來源檔:{topic['path'].name}(唯讀)")
    st.markdown(topic["content"])
