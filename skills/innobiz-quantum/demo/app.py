import streamlit as st

from src.views.topics import render_topic, topics_sidebar

st.set_page_config(page_title="InnoBiz Quantum 知識庫", page_icon="⚛️", layout="wide")

st.sidebar.markdown(
    "🎬 EP01 影片：[創新量子商業模式](https://youtu.be/I839foBunNc)"
)

sel = topics_sidebar()
render_topic(sel)
