---
name: sculta-model
version: 1.2.0
description: >
  以 Sculta（純 Rust headless 3D 多面體建模引擎，原名 forma）進行本機 3D 建模：
  用 Sculta-Pipe DSL 建出水密 3D 模型、strict 驗證不變式、產出 studio render 與工程藍圖，
  並匯出 CAD/glTF 格式；模型演示需要時 hook toolkit-viz（規則不在此重複）。
  Use whenever a task involves 3D mesh/CAD generation, mechanical parts, gears, enclosures,
  brackets, booleans, .glb/.step/.3mf/.stl/.obj/.blend export, 4-view .png studio previews,
  dimensioned .svg engineering blueprints, or the Model Mall demo via Sculta.
  Triggers: sculta, forma, 3D modeling, watertight, boolean, gear, enclosure, flange, glb, step, stl, cad, 模型商城.
---

# Sculta-Model

本機 3D 建模的編排技能：把 Sculta-Pipe 腳本變成 **已驗證的水密實體 → 渲染 → 匯出資產**，並管轄模型商城的演示工具。

## 範圍與權責

- **只做編排**：把建模任務路由進 Sculta 引擎，並強制交付循環（build → verify → render → export）。
- 引擎語言語意、primitive、operation、除錯細節由父級 `sculta` 技能擁有；先讀它，本技能不重述引擎內部。
- Streamlit 展示的規則（架構／元件／版面／3D 模型演示）一律以 `toolkit-viz` 的 SSOT 為準（3D 模型演示見 SSOT.F）；本技能不維護第二份規則。

## 工作流

1. **選介面** — MCP 工具 `eval` / `inspect` / `tx` / `export`，或 CLI：
   `sculta eval --strict --scene --out out.glb --render out.png --draw out.svg script.sculta`
2. **設定單位** — 機械件／3D 列印開頭寫 `units("mm")`。
3. **批次建模** — 一個零件／組件一次 eval：共用參數用 scalar、`def name(p1, p2=default)=expr` 巨集、comprehension、`_tmp` 區域變數；MCP 的 scalar 可跨 eval 保留（`tx` 可回滾）。
4. **Strict 驗證** — 必須 `WT=ok NM=0 B=0`；strict 模式失敗會自動回滾；有效但想撤銷的編輯用 `tx(action="undo")`。
5. **渲染 + 匯出** — 多零件組件一律加 `--scene` / `scene: true`；依目標格式匯出；中間物用 `del("name")` 清理。

## 驗證門檻

| 檢查 | 必要條件 |
|---|---|
| 水密性 | `WT=ok` |
| 非流形邊 | `NM=0` |
| 邊界迴圈 | `B=0` |
| 回滾 | strict 失敗自動回滾 |

依用途的交付門檻：列印 → `units("mm")` + 功能孔徑；展示 → `.png` + `.svg`；匯出 → `.glb` / `.step` / `.3mf` / `.stl` / `.obj`。

## 演示（需要時 hook toolkit-viz）

- 本技能只負責建模與交付資產（`.glb`／`.png`／`.svg`／`.sculta`）。
- **模型演示的規則以 `toolkit-viz` 的 SSOT.F（3D 模型演示）為唯一來源**：2D → matplotlib only、3D → pyvista + panel（VTK pane → `st.iframe`）、sidebar `st.radio` 選單一物件、`st.tabs` 四頁、BASE 路徑解析、驗證後交付。
- 使用者要「演示／展示模型」時：hook `toolkit-viz`，本技能不重複其規則。
- 既有演示：`~/模型商城/`（Streamlit，`127.0.0.1:8502`）。

## 疑難排解

- 貫穿孔：切割用的圓柱/方塊要比目標實體高。
- 疊接：`add()` 時稍微重疊（約 0.02 單位），不要零厚度相接。
- 挖空：先 `bevel` 再 `shell`。
- 多孔：用 `at=[...]` 批次切割，不要串接多次 `cut()`。
- GLB 載入：`trimesh.load` 可能回傳 `Scene`，需取 `next(iter(mesh.geometry.values()))`。

## 參考

- `references/recipes.md` — 已驗證 recipes（齒輪對、外殼、螺栓、馬克杯、法蘭）。

## 指令

```bash
sculta --version
sculta spec
sculta spec --topic deform
sculta lint --json script.sculta
sculta eval --strict --critique --scene --out out.glb --render out.png --draw out.svg script.sculta
sculta inspect out.glb
```

## 來源

2026-12-08 安裝 forma → sculta 並完成首次本機建置時誕生。首個已驗證模型：兩齒輪傳動組（`pinion` + `wheel`），strict 通過 `WT=ok NM=0 B=0`，`unit=mm`，產出 `gears.glb/.png/.svg`。v1.1.0 加入模型商城演示工具規則。
