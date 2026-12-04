---
name: mindmap-viz
description: >
  Use when the user wants to visualize a skill hierarchy / knowledge into an SVG
  mindmap, or run the demo drawing + validation step of viz-router without re-deriving
  inventory/hierarchy. Triggers on "mindmap-viz", "mindmap svg", "skill map svg", "繪製
  mindmap", "draw skill map". Demo tool: input = skill hierarchy → output = SVG + validate.
---

# Mindmap-Viz — SVG Mindmap Demo Tool

> Extracted from `viz-router` (2026-11-24): owns the 「繪製 SVG mindmap → 驗證」step.

## 用途
- 將 skill hierarchy / knowledge target 視覺化為 SVG mindmap（例如 `skill-map.svg`）。
- 提供繪製 + 驗證（SVG parse）能力，作為獨立 demo tool。

## 介面（Task 1 deliverable）
- **Input**: viz target / skill hierarchy（skill list + parent-child edges）。
- **Output**: SVG mindmap file path。
- **Validate**: 以 SVG parse（`xml.etree.ElementTree`）驗證輸出。

## 流程
1. Receive viz target / hierarchy。
2. Render SVG mindmap。
3. Validate SVG。

## 相依
- `viz-router`（parent）：負責 inventory / hierarchy 決策；`mindmap-viz` 承接繪製 + 驗證 demo 步驟。
- 下游互指 `toolkit-viz`：本技能只產 mindmap SVG + validate，**不負責 Streamlit**；兩階段鏈 `mindmap-viz` → `toolkit-viz` 由 `viz-router` 路由（本技能不自行呼叫 toolkit-viz）。
- Logic check: 2026-12-03 (chain-fix / route-disambiguation) — 補下游互指 `toolkit-viz`，使「先產 SVG 再 Streamlit 呈現」的兩階段鏈可查；判準由 `viz-router` 擁有。Gate 0 explicit consent；Gate 1 pre manifest `mindmap-viz-routefix-pre.sha256`；Gate 2 RED；Gate 3 GREEN。
