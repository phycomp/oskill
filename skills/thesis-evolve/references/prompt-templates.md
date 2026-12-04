# 提示詞範本與理由

這些範本來自實際對話，已在本機驗證過技能路徑與順序。使用時把 `<...>` 換成真實值，並**先載入被呼叫技能的 SKILL.md**，不要只貼範本。

## 步驟 1 — nature-writing（骨架與英文稿）

```
/nature-writing
目標期刊 <venue>；task=manuscript；section=<section>；
language=zh-to-en（來源是中文筆記時）或 en；
依下列圖表與結果先給 claim-evidence map，再重構英文段落；
保留所有數字、圖號、引用，不要用沒有證據的 superlative；
若關鍵證據不足，寫 [Evidence needed: ...] 而不是補空白。
```

理由：`nature-writing/manifest.yaml:66-75` 定義 `language` 軸；`SKILL.md:85` 要求缺證據寫 placeholder。它的產出是英文，所以中文版必須另走步驟 2。

## 步驟 2a — natural-writing（中文版）

```
/natural-writing
language=Chinese；task=draft；intensity=standard；scope=bounded；
依同一份 claim-evidence map 寫中文版；
依 references/chinese-writing.md 避免空泛開場、表演式重要性、
機械句式（不仅…更…、从…到…）、假人味；
保留術語、數字、引用；不要為了順暢改寫定義或符號；
完成後跑 python3 scripts/check_protected_spans.py compare --before <orig> --after <zh-final>。
```

理由：`natural-writing/SKILL.md:41-43` 指定中文走 `references/chinese-writing.md`；`chinese-writing.md:42-44` 的 misfire prevention 避免把正當重複／被動語態也清掉。

## 步驟 2b — natural-writing（英文順稿）

```
/natural-writing
language=English；task=final-pass；intensity=standard；scope=bounded；
貼上步驟 1 的英文草稿；
修句子節奏、重複句型、不必要的連接詞、機械段落對稱；
保留主張、證據關係、術語、數字、引用；
不要引入軼事、情緒、假造引文或第一人稱個性；
完成後跑 protected-span compare。
```

理由：`prompts/long-form-final-pass.md:8-12` 明定 final pass 不重新設計論證；`references/quality-gates.md:5-11` 的 hard gates 保證事實不被改寫。

## 步驟 3 — academic-humanizer（學術去味）

```
/academic-humanizer
貼上步驟 2b 的英文定稿；
match my voice from prior_paper.pdf；target venue: <venue>
```

理由：`SKILL.md:50-138` 是 34 類 academic tell；`SKILL.md:158-173` 做主張—證據動詞分級；`SKILL.md:177-182` 匹配作者語音；`SKILL.md:154,260-261` 保證不改數字、方程、引用。它要求 `same structure and content`（`SKILL.md:42`），所以必須排在結構改完之後。

## 強度與範圍怎麼選

| 草稿狀態 | intensity | scope |
|---|---|---|
| 結構已定、只差局部僵硬 | minimal | in-place |
| AI 味明顯、句子與連接詞重複（常見） | standard | bounded |
| 邏輯或語音根本通用（少見，且要重新跑 nature-writing） | aggressive | structural |

 academically 場景的預設是 `minimal + in-place`（`natural-writing/references/routing.md:34`），但那是**保守起點**，不是最佳設定；依草稿實際狀況覆蓋。

## 常見台灣／中文作者在英文稿的額外檢查

可另外載入 `~/.agents/skills/nature-writing/references/chinese-author-workflow.md`，處理時態、單複數、topic-comment 結構與「的…的」堆疊。它屬於 `nature-writing` 的按需參考，不是第三步的一部分。

## 為什麼不是nature-polishing

`nature-polishing` 更適合「英文已定稿、只差句子級潤色」，但本機尚未安裝。在它缺席的狀態下，以 `natural-writing`（English final-pass）+ `academic-humanizer` 覆蓋同一需求；若日後安裝 `nature-polishing`，可取代步驟 2b 的英文端。
