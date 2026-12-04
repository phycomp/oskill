---
name: thesis-evolve
description: Use when 使用者提到「論文」或「草稿」，要以中英文雙版本撰寫或修改科學論文／學位論文、分析草稿內容、寫作論文，需要去除 AI 味、讓內容順暢自然，或不確定何時該用 nature-writing、natural-writing、academic-humanizer 及其先後順序。適合雙語草稿、分析草稿、技能進化科研寫作草稿、章節重構、投稿前定稿與中文筆記轉英文手稿。所有回覆與產出文件使用繁體中文（正體）。
---

# Thesis Writing — 雙語論文寫作編排

## Overview

這是一個**編排技能**，不是新的寫作規則。它把對話中已驗證過的三技能流程固化：先由 `nature-writing` 建立論證骨架與英文稿，再由 `natural-writing` 處理中英文順暢度，最後由 `academic-humanizer` 清除學術 AI-tell 並守住數字與引用。

核心原則：**同一份 claim-evidence map 是中英文版的單一真相來源**。不要先寫一版再機器翻譯另一版；兩版都從同一份證據表長出來，再用 protected-span 比對交叉驗證。

## 語言與輸出硬規則

- **所有對話回覆、說明、產出文件一律使用繁體中文（正體中文），不使用簡體中文。**
- 這條規則優先於任何被 hook 的 child skill 本身的書寫語言：即使讀到的 child skill 文件或提示詞是簡體，對使用者的回覆與交付文件仍須是繁體。
- 英文論文稿件本身是交付標的，不受此限；但包裹它的說明、註釋、交付報告仍用繁體。

## 分析草稿內容與寫作論文

當使用者要求「分析草稿內容」「寫作論文」「幫我寫論文」時，由本技能編排，不另起非正式流程：

1. **先分析草稿**：把草稿的每條主張對應到證據，建立或更新 claim-evidence map（SSOT），標明每條主張的證據階梯與可否證條件；證據不足處如實標註，不補假結果。
2. **再寫作論文**：以同一份 SSOT 為單一真相來源，依下方 Procedure 的 `nature-writing` → `natural-writing` → `academic-humanizer` 順序長出論文；中英文版都從 SSOT 產生，不互為機器翻譯。
3. 分析與寫作都遵守上方的繁體中文硬規則（英文稿件除外）。

## 技能進化科研寫作草稿：兩項必備內容

當草稿主題涉及「技能進化」（含 `evolv-skill`／`evolv-router`／`darwin-skill`／`meta-evolve`、棘輪／盲評／L1–L2 進化流程，以及 VER-CCMCE 這類進化方法論文）時，下列兩項為**必備**，不可省略；中英文版都從同一份 SSOT claim-evidence map 長出，不互為翻譯：

1. **主要論文貢獻**：明確寫出相對於既有方法的可驗證新主張（不是「我們做了 X」的程序叙述），每條對應證據階梯、可否證條件與證據來源；無證據支持的宣稱保留為「待驗證」，不補假結果。
2. **與其它參考論文的作法比較**：至少與一篇明確引用的參考論文逐項比較（問題設定／方法設計／驗證方式／適用範圍與限制），指出差異與本研究適用邊界；找不到可比對象時如實標註搜尋範圍與「無可直接比較的參考論文」，不得隱去比較章節。

分析草稿時先檢查這兩項是否已在 SSOT 中佔位；缺任一項即回到「分析草稿內容與寫作論文」步驟 1 補齊，再進入寫作。

## When to Use

- 需要同時交付中文版與英文版論文／學位論文段落。
- 中文研究筆記要轉成英文手稿，且要保持證據與期刊語氣。
- 草稿有明顯 AI 味（公式化開場、過度重要性、rule-of-three、長句堆疊、em-dash）。
- 論證結構混亂，需要章節級重構而不只是句子潤色。
- 不確定三個技能該怎麼排、怕順序錯掉。

**Not for：**

- 補文獻／查證引用 → `nature-citation`（Nature/CNS 嚴格範圍）或 `nature-academic-search`（廣泛檢索）。
- 投稿前模擬審稿 → `nature-reviewer`；審稿意見回覆／返修信 → `nature-response`。
- 非學術散文或社群文案 → 單獨用 `natural-writing`。
- 英文已定稿、只差句子級潤色或 LaTeX 版面 → 理想是 `nature-polishing`（本機尚未安裝時，由本流程的步驟 2+3 覆蓋）。

## Quick Reference

| 階段 | 技能 | 負責 | 明確不負責 |
|---|---|---|---|
| ① 骨架 | `nature-writing` | 章節重構、claim-evidence map、期刊對齊、`zh-to-en` | 中文輸出、句子級去 AI 味 |
| ② 雙語順稿 | `natural-writing` | 中文寫作／英文 final-pass、語音校準、protected-span 比對 | 學術 AI-tell 清單、期刊契約 |
| ③ 學術守門 | `academic-humanizer` | 34 類學術 AI-tell、主張—證據動詞分級、保數字引用 | 中文規則、結構重排 |

關鍵路徑（本機已驗證存在）：

- `~/.agents/skills/nature-writing/manifest.yaml:66-75` — `language` 軸只有 `en`／`zh-to-en`
- `~/.agents/skills/natural-writing/SKILL.md:12-19,31-35` — 四控制項與 protected-span 腳本
- `~/.agents/skills/natural-writing/references/routing.md:34` — 學術場景預設 `minimal + in-place`
- `~/.agents/skills/academic-humanizer/SKILL.md:42,154` — same structure and content、不改數字引用

## Procedure

### 0. 前置檢查

確認三個技能都在（`~/.agents/skills/` 下），且 `nature-shared/` 存在（`nature-writing` 的硬依賴）。缺任一個先安裝／補依賴，不要在缺件狀態下硬跑。

### 1. 用 nature-writing 建立骨架與英文稿

**先載入該技能的 SKILL.md 與 manifest.yaml 再操作，不要凭記憶模仿它的規則。**

```
/nature-writing
目標期刊 <venue>；task=manuscript；section=<section>；
language=zh-to-en（來源是中文筆記時）或 en；
依圖表與結果先給 claim-evidence map，再重構英文段落；
保留所有數字、圖號、引用，不要用沒有證據的 superlative。
```

产出：**claim-evidence map + 英文草稿**。把這份 map 保存下來，它是後面兩步的輸入。

> `nature-writing` 的 `language` 軸只輸出英文，**不能靠它寫中文版**。

### 2. 用 natural-writing 做雙語順稿

**先載入 `natural-writing/SKILL.md` 與對應語言／強度參考再操作。**

中文版：

```
/natural-writing
language=Chinese；task=draft；intensity=standard；scope=bounded；
依同一份 claim map 寫中文版；
避免空泛開場、表演式重要性、機械句式、假人味；
保留術語、數字、引用；完成後跑 check_protected_spans.py compare。
```

英文版最終順稿：

```
/natural-writing
language=English；task=final-pass；intensity=standard；scope=bounded；
貼上步驟 1 的英文草稿；修節奏、重複句型、不必要的連接詞；
不要改動主張、數字、引用；跑 protected-span compare。
```

若草稿其實很乾淨，可把英文端降到 `minimal + in-place`；若 AI 味很重，明確用 `standard + bounded`，**不要跳到 structural**（會破壞步驟 1 建立的論證）。

### 3. 用 academic-humanizer 做英文學術最後守門

**先載入 `academic-humanizer/SKILL.md` 再操作。**

```
/academic-humanizer
貼上步驟 2 的英文定稿；
match my voice from prior_paper.pdf；target venue: <venue>
```

它會清掉 `paves the way`、`to the best of our knowledge`、rule-of-three、em-dash、over-claim，並把 `prove` 降級為證據支持的動詞，同時確認段落數與數字／引用完全不變。

> **不要對中文版呼叫 academic-humanizer** — 它沒有中文規則。

### 4. 交付前驗證

- 跑 `python3 ~/.agents/skills/natural-writing/scripts/check_protected_spans.py compare --before <orig> --after <final>`，缺任何 protected span 就復原或向使用者說明。
- 檢查英文版段落數與步驟 1 一致（`academic-humanizer/SKILL.md:45-46`）。
- 中英文版逐條比對 claim-evidence map：數字、圖號、引用、術語是否一致。
- 倫理：不虛構結果或引用；不宣稱可通過 AI detector；依期刊政策揭露 AI 協助。

完整提示詞範本與理由說明見 `references/prompt-templates.md`。

## Routing Rules

| 使用者意圖 | 呼叫 | 理由 |
|---|---|---|
| 「論文／草稿／分析草稿內容／寫作論文」 | 本技能（`thesis-evolve`） | 觸發詞命中；先建立 SSOT claim-evidence map 再編排三技能寫作 |
| 「技能進化」科研寫作草稿 | 本技能（`thesis-evolve`） | SSOT 必備兩項：主要論文貢獻、與其它參考論文的作法比較 |
| 「幫我重構 discussion／把中文結果寫成英文」 | `nature-writing` | 唯一能做章節級論證重構與 `zh-to-en` |
| 「中文版順一下／去掉模板感／更像人寫的」 | `natural-writing`（Chinese） | 唯一有中文症候群與 misfire prevention |
| 「英文這段讀起來不順」 | `natural-writing`（English final-pass） | 節奏／連接詞／重複框架 |
| 「英文這段 AI 味太重／像在灌水」 | `academic-humanizer` | 學術專用 34 類 tell，且守數字引用 |
| 「幫我找文獻支持這個主張」 | `nature-citation`／`nature-academic-search` | 不在本流程內 |
| 「模擬審稿／寫 rebuttal」 | `nature-reviewer`／`nature-response` | 不在本流程內 |

## Common Mistakes

| 症狀／藉口 | 現實與修正 |
|---|---|
| 「先去 AI 味再重構比較快」 | `academic-humanizer` 要求 same structure and content；先跑它等於鎖死還沒定型的結構。**順序固定：結構 → 順稿 → 去味** |
| 「nature-writing 順便寫中文版」 | 它的語言軸只有 `en`／`zh-to-en`，輸出是英文；中文版走 `natural-writing` |
| 「academic-humanizer 也清一下中文」 | 它全文沒有中文規則；中文的去味靠 `natural-writing/references/chinese-writing.md` |
| 「學術場景就 doubling minimal + in-place」 | 那是 `routing.md:34` 的預設；草稿 AI 味重時會太保守，改 `standard + bounded`，但別用 structural |
| 「順稿完應該沒改到數字吧」 | 一定要跑 protected-span compare；術語／數字被「順得更順」是常見失敗 |
| 「nature-shared 也拿出來跑一下」 | 它是共用依賴，由 `nature-writing` 按需載入，不要單獨呼叫 |
| 「順便把文獻也補了」 | 那會讓流程失焦；補文獻是 `nature-citation` 的獨立任務 |

## Verification

- [ ] 三個技能與 `nature-shared` 都存在
- [ ] 所有回覆、說明與產出文件為繁體中文（正體）；英文稿件本身除外
- [ ] 分析草稿時先建立／更新 claim-evidence map（SSOT），寫作時中英文版都從它產生
- [ ] 技能進化類草稿具備「主要論文貢獻」章節，每條對應證據階梯與可否證條件
- [ ] 技能進化類草稿具備「與其它參考論文的作法比較」章節，或如實標註無可比對象與搜尋範圍
- [ ] 兩版皆跑過 protected-span compare，missing = 0
- [ ] 英文版段落數未被去味階段改變
- [ ] 中英文版的數字、圖號、引用、術語逐條一致
- [ ] 無虛構內容；AI 揭露依目標期刊政策處理

## Related Skills

`nature-writing`（骨架）、`natural-writing`（雙語順稿）、`academic-humanizer`（學術守門）、`nature-shared`（依賴）、`nature-citation`／`nature-academic-search`／`nature-reviewer`／`nature-response`（外圍 stages）。
