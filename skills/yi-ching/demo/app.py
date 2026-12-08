import streamlit as st

from src.views.topics import render_topic, topics_sidebar

st.set_page_config(page_title="易理知識庫", page_icon="☯", layout="wide")

sel = topics_sidebar()
render_topic(sel)
