import streamlit as st

from src.data import load_topics, search_hits


def topics_sidebar():
    """sidebar 放全域控制:子主題單選(radio)與搜尋列(text_input);回傳 (sel, query)。"""
    topics, errors = load_topics()
    st.sidebar.title("📖 聖經證道")
    if errors:
        st.sidebar.error("\n".join(errors))
    query = st.sidebar.text_input("🔍 搜尋關鍵字", key="bible_search")
    labels = [t["title"] for t in topics]
    sel = st.sidebar.radio("子主題", labels, key="bible_subtopic") if labels else None
    return sel, query


def render_topic(sel, query):
    """只渲染選定子主題;有搜尋字時改列命中行。"""
    topics, errors = load_topics()
    if errors:
        st.warning("部分來源讀取失敗:" + ";".join(errors))

    if query.strip():
        hits = search_hits(topics, query)
        st.subheader(f"搜尋「{query}」命中 {len(hits)} 行")
        if hits:
            st.markdown("\n".join(f"- **{t}:{i}** {line}" for t, i, line in hits))
        else:
            st.info("無命中。")
        return

    if sel is None:
        st.info("沒有可展示的主題。")
        return
    topic = next((t for t in topics if t["title"] == sel), None)
    if topic is None:
        st.error("選定的主題已不存在,請重新選擇。")
        return
    st.caption(f"來源檔:{topic['path'].name}(唯讀)")
    st.markdown(topic["content"])
