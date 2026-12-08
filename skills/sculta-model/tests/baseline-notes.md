# Baseline notes（RED-lite）

本檔記錄「沒有 sculta-model 技能」時，實際發生過的缺口，作為本技能存在的依據。

## 觀察到的 baseline gap

任務：安裝 forma（後更名為 sculta）3D 建模技能 + 建置本機 3D 模型，沉澱成可重用的建模技能。

1. **引擎與編排分離**：sculta 提供 engine（eval/spec/inspect/export）與文件（SKILL.md/recipes），但沒有「agent 層」的工作流編排（選介面 → units → batch → strict → render → export → cleanup）技能，agent 需自行拼流程。
2. **首次建置驗證路徑不明**：agent 需要知道如何以 `--strict` 跑完整交付鏈（build→render→export）並斷言 `WT=ok NM=0 B=0`，否則容易交付非水密 mesh。
3. **recipes 未沉澱**：多個經典設計（gear pair、flange、enclosure、bolt、mug）只有散落在 engine skill 的 SKILL.md §4，未收斂成可引用的 recipes。

## 若沒有本技能，最可能的失敗

| 失敗模式 | 後果 |
|---|---|
| 直接改 engine 內部文件 | agent 上下文膨脹，token 效率低 |
| 跳過 strict 驗證直接 export | 可能交付 boundary/non-manifold mesh |
| 多零件 assembly 忘 `--scene` | 只匯出最後一個 part |
| bevel 與 shell 順序錯 | 內外壁不對稱 |

## RED-lite 紀錄

- 2026-12-08：以 `sculta eval --strict` 實跑 gear pair，PASS（`WT=ok NM=0 B=0`，`unit=mm`），驗證本技能工作流的可行性。
- 2026-12-08：flange strict build PASS（`WT=ok NM=0 B=0`）。
