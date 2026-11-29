# 設計：Streamlit 沉澱成果展示頁（graph.html）

## 意圖與緣由

把本輪蒸餾／對照／O-HME 的沉澱成果做成一個**本機** Streamlit 頁，核心是直接展示
`graphify-out/graph.html`（Graphify 既有產物：148 節點 / 233 邊 / 9 超邊 / 13 社群，
含公式 (17)–(23)），讓成果可被瀏覽，而不重畫一張圖。

## 目標

- 單一 `app.py`，零新增套件（Streamlit 1.67.0 本機已裝）。
- 上方四個指標卡：nodes / edges / hyperedges / communities，數字直接讀 `graph.json`，不硬編碼。
- 可讀的公式 (17)–(23) 索引，標明「本研究擴充，非論文推導」。
- 如實呈現負結果（目前不能宣稱 O-HME 優於 AHME）。
- 全寬嵌入原本的 `graph.html`，保留 Graphify 自身的搜尋／社群互動。
- `README.md` 補一段展示頁跑法。

## 非目標

- 不修改 `graph.json`、`GRAPH_REPORT.md`、`graph.html` 的內容。
- 不部署到 Streamlit Cloud / Hugging Face（使用者未要求）。
- 不新增依賴、不換模型、不 fine-tune。
- 不宣稱重現論文 benchmark、SOTA 或收斂定理。

## 反目標（做了就算失敗）

- 把負結果藏起來或調成好看的數字。
- 讓公式索引再被 hyperedge 截斷，或使用 `Community N` 佔位標籤。
- 在頁面裡偷偷改寫指標，使其與 `graph.json` 不一致。

## 約束

- 專案核心是純標準庫原型（`pyproject.toml` dependencies 為空）；展示層是可選附加，
  因此 **不**把 Streamlit 寫進核心 dependencies，只在 README 標註可選需求。
- `graph.html` 從 `https://unpkg.com/vis-network@9.1.6/...` 載入 JS，iframe 需能存取網路；
  若離線，圖本體會空白，頁面其餘章節仍可用。
- 所有產物為本機檔案，工作目錄非 git repo，不 commit、不 push。

## 做法（已選 A）

取決於對話中已選的 A：「指標與公式索引加嵌入」。B（純嵌入最小頁）看不到沉澱脈絡；
C（原生重繪）偏離需求且要新依賴，故不採。

具體設計：

1. 新增 `/home/sam/metaskill-evolve-impl/app.py`。
2. 用 `@st.cache_data` 讀 `graphify-out/graph.json`，取出：
   - `len(nodes)`、`len(links)`、`len(hyperedges)`、`analysis` 中的社群數（或節點上的 community 標籤數）。
   - 節點 label 中以 `公式 (17)`…`公式 (23)` 開頭者，按編號排序成索引。
3. 頁面結構：
   - `st.title` + 一句來源說明（=self-built / local / 非公開 benchmark，不可與論文 31B Table 1 比較）。
   - `st.metric` 四卡（欄位寬度四等分）。
   - `st.subheader("O-HME 新增公式 (17)–(23)")` + 七條條列 + 「本研究擴充，非論文推導」註記。
   - `st.subheader("如實紀錄的負結果")` + 固定文字區塊。
   - `st.expander("稽核報告 GRAPH_REPORT.md")` 放全文。
   - `st.subheader("互動知識圖譜")` + `st.iframe(html_text, height=900)`。
4. 使用 `st.iframe`（Streamlit 1.67 新增）而非已弃用的 `st.components.v1.html`
   （官方標示 remove after 2026-06-01）；它接受本機 HTML 字串或 Path，故不需要 `static/` 後備。
5. 更新 `README.md`，加「展示頁」一節：`streamlit run app.py`，並註明需 Streamlit（可選）。

## 留給實作者的判斷

- `st.metric` 的欄位順序與視覺微調由實作者決定，不影響資料內容。
- 若 `graph.json` 的社群數無法直接取得，以 `.graphify_analysis.json` 的 `communities` 鍵數為準，
  並在頁面註明來源；兩者應同為 13。
