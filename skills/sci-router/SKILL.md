---
name: sci-router
description: "Use when a scientific/physical topic must be routed across its lifecycle — local files + arXiv → references/paper, scientific results or concept verification → showcase, product concept → market research/business plan, visualization, or pushing artifacts. This skill is a goal→hook router only; it does not repeat child pipelines. Triggers include 科學蒸餾, 主題沉澱, 整理文件成主題文檔, 冷製程, 材料資料庫, 寫論文, 投稿, 科學成果展示, 市場研究, business plan."
metadata:
  display: Sci Router
  origin: custom
  version: "2.0.0"
  status: draft
  manuscript: nature-writing v1.5.0 (2026-11-23)
---

# Sci Router v2.0.0 — Goal → Hook 路由

## 定位（v2.0.0 收斂）

`sci-router` **只做目標判別與下級 hook 決策**，不再持有 S1–S7 蒸餾管線全文、圖表合約或商業計畫步驟。那些規則各有唯一來源：

- 通用蒸餾流程 → `topic-distill`（6 階段）
- 文獻查詢 → `arxiv-search`
- 科學結果／概念驗證／產品→商業計畫 → `sci-sediment` v2.0.0（共用核心 C1–C4 + Branch A / B）
- 視覺化 → `viz-router` → `topic-viz`
- 推送 → `quantum-website`／`ytauto`／`gws-drive-upload`（by goal）

> 需要時才 hook：按**工作目標**而非技能名決定。hook 而不要在下級重複其步驟；沒有對應目標就不要 hook。

## Goal → Hook 對照表

| Goal（可觀察條件） | Hook | Skip when |
|---|---|---|
| 本地科學主題 → arXiv → structured references／paper | `topic-distill`（local discovery + clustering）＋ `arxiv-search`（citation pool）；證據 gate 指向 `sci-sediment` 共用核心 C1–C4 | 無本地來源、或只需單純文獻查找 |
| 推導／文獻交叉／模擬／量測 → 可展示結果（四區塊） | `sci-sediment` Branch A | 無驗證主張 |
| 概念／模型是否成立、邊界為何（原 `sci-concept-valid`） | `sci-sediment` Branch A | 無文獻／計算可查 |
| 產品概念 → 市場研究／商業計畫（11 步驟） | `sci-sediment` Branch B | 無 CEO／Architect／DevOps artifacts |
| 蒸餾／沉澱內容 → mindmap／視覺化 | `viz-router` → `topic-viz` | 純文字摘要即可 |
| 推送（Streamlit／社群／Drive） | `quantum-website`／`ytauto`／`gws-drive-upload` by goal | 使用者未要求發布 |

## 路由判準（不重述下游規則）

1. **引用可追溯**：任何主張要能追到本地來源＋arXiv／DOI／URL＋日期；不可憑記憶編造書目或數字。
2. **爭議標註**：公開爭議（如未閉合的 Majorana 主張）要附 dispute note，不靜默採納。
3. **EN/ZH 一致**：雙語撰寫時結構／邏輯／論證一致；只允許必要翻譯差異。
4. **非 arXiv 文獻**預設排除；重新納入需逐主張再驗證。
5. `npx skills add …`（未釘版本安裝）不在任何版本的指引中 — 只從釘住來源安裝。

上述判準的**完整規則**在 `sci-sediment` 共用核心 C1–C4；本檔只保留路由所需的判別面。

## 明確父節點（跨 family）

| Target family | Explicit parent |
|---|---|
| `sci-sediment` / `sci-concept-valid`（deprecated） | `sci-router`（本 skill） |
| `topic-xxx` | `topic-distill` / `distill-router` |
| `viz-xxx` | `viz-router` → `mindmap-viz` |
| `push-xxx` | `push-router` / `quantum-website` |

## Version Log

- 2.0.0 — 收斂為純 goal→hook router：移除 S1–S7 管線全文與 8 gates 細部（改引用 `topic-distill`／`arxiv-search`／`sci-sediment` 共用核心）；新增 Goal→Hook 對照表與明確父節點表；`sci-research-distill` 已降為 `sci-sediment` 的 deprecated alias。
- 1.4.2 — `sci-concept-valid` 併入 `sci-sediment`；概念／模型驗證改 hook `sci-sediment`。
- 1.4.1 — 新增 child `sci-sediment`。
- 1.4.0 — manuscript 重構為 v1.5.0；新增 P3-packaged gate；移除未釘版安裝指引。
- 1.3.0 — arXiv／DOI／日期 contract 與 source-mapping gates。

Logic check: 2026-11-25 (rev-skill / A) — Gate 1 `sci-router-pre.sha256`；Gate 2 RED `tests/test_v2_router.py` 3 項失敗 exit=1；Gate 3 GREEN 移除 S1–S7 全文、改為 Goal→Hook 路由。與 `sci-sediment` v2.0.0、`sci-research-distill` deprecated alias 同步。
Logic check: 2026-11-26 (rev-skill / quantum-website 規則搬移) — 現行引用同步指向 `quantum-website`；僅引用同步，規則語意不變。Gate 0 explicit consent；Gate 1 `sci-router-qw-move-pre.sha256`；Gate 2 RED `tests/test_quantum_website_rule_move.py`；Gate 3 GREEN；Gate 5 drift 僅預期檔。
