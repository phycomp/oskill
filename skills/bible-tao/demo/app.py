import streamlit as st

st.set_page_config(page_title="聖經證道知識庫", page_icon="📖", layout="wide")

from src.views.topics import render_topic, topics_sidebar

sel, query = topics_sidebar()
render_topic(sel, query)
