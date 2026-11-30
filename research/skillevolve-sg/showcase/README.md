# SkillEvolve-SG 成果展示工具

一個唯讀的 Streamlit 展示工具，用來呈現 skillevolve-sg 論文成果。所有數字即時從原始 JSON／Markdown 讀出，**不 hard-code、不編造**；缺檔或缺值一律顯示 `MISSING`。

## 執行

```bash
cd research/skillevolve-sg/showcase
streamlit run app.py
```

需要 `streamlit`（本機已確認 1.57.0 可用）。无需 API key、不連線 LLM、不推送遠端。

## 資料來源（唯讀，SSOT 為 `src/data.py::load_all()`）

| 內容 | 來源 |
| --- | --- |
| 實驗結果、對照、verdict | `experiments/*.json`、`experiments/local_llm/*.json` |
| 論文標題／scope／元件／Phase 2 | `paper/skillevolve-sg.md` |
| 圖譜 | `showcase/skillevolve_graph.json`（由 `src/build_graph.py` 產生） |
| 模組地圖 | `showcase/module_map.html`（內嵌 Mermaid 11 CDN） |
| 原始 graphify 圖 | `graphify-out/graph.json`、`GRAPH_REPORT.md` |

## 五個視圖

1. **論文定位與總覽** — scope label、dual-track、元件表、六層路由 `s/ψ/σ/α/π/ε`、Phase 2 狀態。
2. **演算法與圖譜** — 過濾 519 個 `graphify` 整包匯入噪音，只聚焦 `paper/component/module/experiment` 節點；數字即時算出。
3. **2×2 對照設計** — 正確對照：A→B／C→D 隔離 `K_max`，A→C／B→D 隔離 cross-branch，C→B 為 confounded；`results` 為空如實保留。
4. **正負結果** — `hop_efficiency` 的負結果與 `transfer_distill` 的弱 baseline 警告並列，**不合併成單一 gain**。
5. **證據紀律** — judge 不進 U/ΔU、Phase 2 未執行不引用、失敗留痕、負結果並列、弱 baseline 警告；缺檔清單如實揭示。

## 約定

- **不進入、不修改 `quantum_website`**；展示位置與部署平台分離。
- 不 commit、不 push、不設 remote；變更留在工作區由使用者決定。
- 不輸出任何憑證或 token 值。
- `module_map.html` 可獨立用瀏覽器開啟（Mermaid 11 CDN）。

## 資料紀律提醒

- `hop_efficiency.json` 的 `K_target_saved_by_ahme = -0.175` 是負結果，如實呈現，不調整到好看。
- `transfer_distill.json` 的 `K_D_saved_by_ahme = 17.8` 附「弱 baseline 假象、不得宣稱 routing efficacy」警告，與上者並列而非合併。
- Phase 2（`violation_rate` 操作定義等）僅有設計，未執行，不得引用為結果。
