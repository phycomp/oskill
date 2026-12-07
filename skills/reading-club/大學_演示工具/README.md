# 大學演示工具

《大學》主題蒸餾成果的獨立 Streamlit 演示工具。資料直接讀取同層的 `大學_蒸餾/`（13 份 md），**不註冊** `toolkit-viz/data/topics_index.json`，也不依附 `quantum_website`。

## 啟動

```bash
/home/sam/.venvs/toolkit-viz/bin/python -m streamlit run app.py --server.port 8503
```

## 結構

```
app.py                  # 單一入口；st.set_page_config 唯一呼叫處
src/data.py             # 同源資料讀取：load_docs / read_doc / split_sections
src/views/da_xue.py     # da_xue_sidebar / render_da_xue
tests/test_app.py       # AppTest 9 項驗收
```

## 遵循的規則

規則來源：`~/.opencode/skills/toolkit-viz/SKILL.md`「Streamlit 規則（SSOT）」A–D。

- A.1 單一入口 `app.py` + `src/data.py` + `src/views/*`；無 `pages/`、無 `st.navigation`。
- A.2 `st.set_page_config` 只在 `app.py` 呼叫一次。
- A.3 同源快照：sidebar 選項與內容都來自同一份 `大學_蒸餾/`；缺來源時顯示 `errors`/降級，不編造內容。
- A.4 路徑由檔案位置相對推導，不硬編絕對路徑。
- B.1 單選用 `st.sidebar.radio(..., horizontal=True, key="da_xue_topic")`；無 `st.selectbox`。
- B.2 直接呈現章節，不折疊。
- B.3 無 `use_container_width`。
- C sidebar 9 項（總覽＋8 子主題），`render_da_xue(sel)` 只渲染選定檔。

## 版本用語

總覽頁的提示區分三系統，不混講：朱子章句本「新民」＋補傳、古本「親民」無補傳、《大學證釋》「親親」無補傳。工具的提示只是導覽；逐字引證一律回讀 `大學_蒸餾/` 與其標註的本地來源。

## 驗證

```bash
/home/sam/.venvs/toolkit-viz/bin/python -m py_compile app.py src/data.py src/views/da_xue.py tests/test_app.py
/home/sam/.venvs/toolkit-viz/bin/python -m unittest discover -s tests -v
```
