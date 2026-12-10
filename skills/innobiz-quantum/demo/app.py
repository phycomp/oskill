import streamlit as st
from pathlib import Path

from src.views.topics import render_topic, topics_sidebar

st.set_page_config(page_title="InnoBiz Quantum 知識庫", page_icon="⚛️", layout="wide")

BASE = Path(__file__).resolve().parent
EP01_VIDEO = BASE / "assets" / "ep01-innobiz-quantum.mp4"

# 本機 Streamlit 演示規則（toolkit-viz SSOT B.5）：自製影片一律以 st.video 展示，不只放外連。
st.subheader("🎬 EP01｜創新量子商業模式：QCaaS、次系統與 PQC 遷移一次看懂（5 分 01 秒）")
if EP01_VIDEO.is_file():
    st.video(str(EP01_VIDEO))
else:
    st.error(f"找不到 EP01 影片檔：{EP01_VIDEO}")
st.caption("YouTube：https://youtu.be/I839foBunNc（edge-tts HsiaoChen 人聲、zh-TW 字幕軌）")

sel = topics_sidebar()
render_topic(sel)
