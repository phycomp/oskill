# MetaSkill-Evolve · 最小可跑原型

> **toy verification，不是 benchmark 結果。** 這是從 arXiv:2607.05297 蒸餾出的機制原型，backbone 是 deterministic mock，沒有接真實模型、沒有 fine-tune。

只用 Python 標準庫（`sqlite3`、`unittest`、`json`、`dataclasses`），不裝任何套件。

## 跑法

```bash
cd /home/sam/metaskill-evolve-impl
python3 -m unittest discover -s tests -v
python3 main.py
```

## 元件對應

| 檔案 | 論文機制 | 出處 |
|---|---|---|
| `mes_dag.py` | 分支狀態 b=(s,m,h) 存 SQLite DAG；lineage／inspiration 兩種邊；ΔU≤0 仍持久化 | §3.3 |
| `frontier.py` | score = η1·U + η2·P̂ + η3·N，N=1/(1+times_selected) | §3.3 |
| `fast_loop.py` | 最差單例診斷；另一 validation batch 算 ΔU 才決定去留 | §3.4 |
| `slow_loop.py` | 合成 meta-failure trace；整組改五檔；child k+1 讀 child k | §3.5 |
| `main.py` | 用 mock backbone 串起完整迭代 | — |

## 共用度量（兩軌一致）

- U = 固定、分層抽樣的 validation 案例通過率
- ΔU = child 減 parent 在同一組案例的通過率差
- LLM judge 只出診斷標籤，不進 ΔU；本原型用 deterministic checker

## 展示頁（可選）

Streamlit 只作為展示層，不是核心依賴（`pyproject.toml` 的 dependencies 仍為空）：

```bash
streamlit run app.py
```

頁面讀取 `graphify-out/` 的 `graph.json` / `.graphify_analysis.json` / `graph.html` /
`GRAPH_REPORT.md`，展示指標、公式 (17)–(23) 索引、負結果與互動知識圖譜；
數字一律讀檔，不硬編碼。`graph.html` 從 unpkg CDN 載入 `vis-network`，離線時圖會空白，
其餘文字章節仍可用。

## 已知限制

η=(1.0,0.5,0.25) 與 H=2 只有定性理由、沒有數值推導；本原型把它們當可配置參數，不宣稱通用最優。
