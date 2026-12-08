---
name: metaskill-evolve-review
version: 1.0.0
description: >
  Use when 要檢視、盤點或沉澱 MetaSkill-Evolve（MES）的成果：框架技能保真度、
  track-1 真實 skill 迭代數字、research/skillevolve-sg 原型與實驗、論文初稿狀態，
  或要把檢視結果沉澱成成果文件／案例卡／變更日誌。Triggers: 檢視 MetaSkill-Evolve 成果、
  MES 成果、沉澱成果、框架驗證、FIDELITY、track-1 迭代、ΔU、skillevolve-sg、
  metaskill-evolve-framework、機制驗證 vs benchmark 增益.
---

# MetaSkill-Evolve Review

檢視 MetaSkill-Evolve（MES）工作的成果並把它沉澱成可回查的證據。與 `metaskill-evolve-framework` 分工：框架技能回答「MES 是什麼、怎麼用」，本技能回答「MES 做出了什麼、可信到什麼程度、怎麼記錄」。

**核心不變式（core invariant）：** 證據分兩類，任何時刻不得混用——
- **（A）機制驗證**：deterministic mock／本機小樣本上「流程正確」與 ΔU 的實測。
- **（B）benchmark 增益**：在真實模型與公開 benchmark 上的效能提升。

(A) 永遠不能當 (B) 引用；沒有 (B) 的數字時就寫「尚無」，不補猜、不捏造。

## 1. 證據來源（依序收集，全部可回查）

| 來源 | 路徑（相對 `~/oskill`） | 看什麼 |
|---|---|---|
| 框架技能 | `skills/metaskill-evolve-framework/` | SKILL.md、casebook、references |
| 保真驗證 | `skills/metaskill-evolve-framework/FIDELITY.md` | 封存題增量、邊界測試、兩臂盲評 |
| Track-1 迭代 | `skills/metaskill-evolve-framework/docs/worklogs/` | U／ΔU、RED→GREEN→REFACTOR、停止條件 |
| 原型與實驗 | `research/skillevolve-sg/` | `experiments/*.json`、`tests/`、`paper/` |
| 成果文件 | `research/skillevolve-sg/RESULTS-REVIEW.md` | 上一次檢視的基線 |

## 2. 檢核流程

1. **框架本體**：讀 FIDELITY.md，記下有效增量（只計未見題，開卷題另列）、邊界測試判定。
2. **Track-1 數字**：逐筆對 `U(parent) → U(child) = ΔU`，確認是**同一組 validation 案例**、診斷與驗收批次不相交、停止條件是跑之前寫死的。
3. **原型與實驗**：讀 `experiments/*.json` 的 `note`／`disclaimer` 欄位；刻意留空的欄位視為「未捏造」的正確行為，不是缺漏。
4. **測試狀態**：實跑 `python3 -m unittest discover -s tests`；每個 error 分類為「環境問題（缺套件／外部路徑不存在）」或「回歸」，只有後者算缺陷。
5. **分類證據**：每一項成果標 (A) 或 (B)；標不出 (B) 就明說。
6. **限制對照**：抄下文件自己承認的限制（toy／mock、小樣本、無 multi-seed、參數無數值推導、歸因混淆…），不替它辯護也不誇大。

## 3. 沉澱輸出（依目標選，可全做）

| 目標 | 動作 |
|---|---|
| 成果文件 | 更新或建立 `research/skillevolve-sg/RESULTS-REVIEW.md`（含 A/B 分類與限制） |
| 新案例 | 追加到 `references/casebook.md`（本機案例放「本機實作案例」節，格式六欄）＋同步 SKILL.md 案例索引 |
| 變更日誌 | 依 `task-changelog`：日誌檔＋`references/log-index.md`＋`CHANGELOG.md` 三件套 |
| 新技能 | 依 `dev-skill` D0–D6：`~/oskill/skills/<name>/` → allow-list 母本 → 鏡像 → `SKILLS.md` → `bootstrap.sh` → `check-governance.sh` |

## 4. Common mistakes

1. **把 (A) 當 (B)**：mock 上的 ΔU=+1.0 不等於 benchmark 增益。
2. **只讀 SKILL.md**：真正的數字在工作日誌與 `experiments/*.json`。
3. **把環境性 test error 當回歸**：先看 traceback 是缺模組還是引用的外部路徑不存在。
4. **幫論文補推導**：η 與 H 沒有數值推導就照實寫「空白」。
5. **沉澱完沒同步索引**：casebook 加了卡卻沒更新案例索引；新技能沒進 allow-list。

## References

- 框架本體：`metaskill-evolve-framework`（同一 repo 的 sibling skill）
- 日誌規範：`task-changelog`
- 治理規範：`~/oskill/SSOT.md`
