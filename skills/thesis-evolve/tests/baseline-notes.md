# Baseline notes（RED-lite）

本檔記錄「沒有 thesis-evolve 時」實際觀察到的缺口，作為技能存在的依據。依 `impl-skill` 的 RED-lite 紀律，只寫對話中真正發生過的事，不寫假想情境。

## 觀察到的 baseline gap

使用者在同一段對話先後提出：

1. 「建議在撰寫科學論文 要如何使用上述 混用3個不同技能」
2. 情境限制：「需要中英文版本、去除AI味、內容順暢自然」

沒有本技能時，router 必須現場從三個技能的 SKILL.md／manifest 重新推導：

- `nature-writing` 的 `language` 軸只有 `en`／`zh-to-en`（manifest.yaml:66-75），所以中文版不能靠它。
- `natural-writing` 的學術場景預設是 `minimal + in-place`（routing.md:34），需要依草稿狀態覆蓋。
- `academic-humanizer` 要求 `same structure and content`（SKILL.md:42），所以必須排在結構改完之後。
- `academic-humanizer` 沒有中文規則，中文去味要走 `natural-writing/references/chinese-writing.md`。

 These facts were scattered across three skill trees and had to be re-derived manually. That is the gap this skill closes.

## 若沒有技能，最可能的失敗（待完整 TDD 壓力情境驗證）

| 失敗模式 | 後果 |
|---|---|
| 先跑 academic-humanizer 再重構 | 去味白做；結構改動後可能重新引入模板句 |
| 叫 nature-writing 寫中文版 | 得到英文輸出，或使用者的需求被沉默忽略 |
| 中文版也送 academic-humanizer | 沒有中文規則，AI 味清不掉 |
| 用 minimal + in-place 處理 AI 味很重的草稿 | 改不動，使用者以為技能無效 |
| 忘了 protected-span compare | 數字／引用被「順得更順」而改掉 |

> 依 `skill-crud` §3.5，這是 technique/orchestration 技能，主觀產出為主，本次採 `impl-skill` 的輕量 RED-lite 而非完整 pressure-scenario TDD；若日後出現規則被跳過的證據，應升級為完整 TDD（pressure scenarios + rationalization table + 5+ reps micro-test）。

## 已執行的 GREEN 驗證

- frontmatter `name`／`description` 合法；`description` 以 `Use when...` 開頭且不含流程摘要。
- 技能已被 OpenCode 載入（新的 available-skills 清單出現 `thesis-evolve`）。
- 引用的路徑逐條存在：`nature-writing/manifest.yaml`、`natural-writing/SKILL.md`、`natural-writing/references/routing.md`、`natural-writing/references/chinese-writing.md`、`natural-writing/scripts/check_protected_spans.py`、`academic-humanizer/SKILL.md`。
- 無憑證值、無外部寫入、無可執行破壞性指令。
