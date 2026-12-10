import streamlit as st
from pathlib import Path

from src.views.topics import render_topic, topics_sidebar

st.set_page_config(page_title="InnoBiz Quantum 知識庫", page_icon="⚛️", layout="wide")

BASE = Path(__file__).resolve().parent
EP01_VIDEO = BASE / "assets" / "ep01-innobiz-quantum.mp4"

# 本機 Streamlit 演示規則（toolkit-viz SSOT B.5/B.6）：自製影片以 st.video 展示且須帶字幕。
EP01_SUBS = BASE / "assets" / "ep01-zh-TW.vtt"
st.subheader("🎬 EP01｜創新量子商業模式：QCaaS、次系統與 PQC 遷移一次看懂（5 分 01 秒）")
if EP01_VIDEO.is_file() and EP01_SUBS.is_file():
    st.video(str(EP01_VIDEO), subtitles=str(EP01_SUBS))
elif EP01_VIDEO.is_file():
    st.error(f"找不到 EP01 字幕檔（B.6 發佈前須上字幕）：{EP01_SUBS}")
else:
    st.error(f"找不到 EP01 影片檔：{EP01_VIDEO}")
st.caption("YouTube：https://youtu.be/I839foBunNc（edge-tts HsiaoChen 人聲、zh-TW 字幕軌）")

sel = topics_sidebar()
render_topic(sel)
