import streamlit as st

from src.views.payments import render_payments
from src.views.topics import render_topic, topics_sidebar

st.set_page_config(page_title="InnoBiz Market 知識庫", page_icon="📈", layout="wide")

mode = st.sidebar.radio("模式", ["知識庫", "金流結帳"], key="mode")

if mode == "知識庫":
    sel = topics_sidebar()
    render_topic(sel)
else:
    render_payments()
