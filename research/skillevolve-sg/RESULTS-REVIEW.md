# MetaSkill-Evolve 成果檢視（RESULTS REVIEW）

- 日期：2026-12-08
- 範圍：`metaskill-evolve-framework` 技能、track-1 真實迭代、`research/skillevolve-sg` 原型與實驗、論文初稿狀態
- 結論級別：**（A）機制驗證＝扎實； （B）benchmark 增益＝尚無數字**

> 本文件只記錄實際跑過、可回查的證據。任何 (A) 類證據不得當成 (B) 類結論使用。

## 1. 框架技能本體

`skills/metaskill-evolve-framework/`（SKILL.md + casebook + voice + research 六份來源 + RED 基線）。

FIDELITY.md 的驗證（5 個答題代理、2 個獨立評分代理）：

| 測試 | 結果 |
|---|---|
| 封存題增量（H1–H3 有效題） | 帶 Skill 6 / 裸答 4（+2，達門檻） |
| 開卷題（H4/H5，僅參考） | 帶 Skill 9 / 裸答 4 |
| 邊界測試（可推斷格、沉默與盲區格） | 2/2 合格；未偽造作者立場 |
| 任務測試（兩臂盲評） | 帶 Skill 27 條專屬依據（27 有據 / 0 編造）；裸答 0 |
| 原話核對 | 4 段與 voice.md／SKILL.md 逐字吻合 |

## 2. Track-1 真實 skill 迭代

度量合約：U = 固定分層 validation 案例通過率（確定性 checker）；ΔU = child − parent（同一組案例）。

| 實驗 | 對象 | parent U | child U | ΔU | 判定 | 來源 |
|---|---|---|---|---|---|---|
| T1.3 | `qbit-gate`（退役 demo 路徑殘留） | 0.000（0/6） | 1.000（6/6） | **+1.000** | 保留；S1 饱和停止 | `docs/worklogs/2026-11-27-qbit-gate-real-iteration.md` |
| T1.5 R1 | `rev-skill`（族跡規則壓過抽象規則） | 0.250（1/4） | 1.000（4/4） | **+0.750** | 保留 | `docs/worklogs/2026-11-27-rev-skill-semi-auto.md` |
| T1.5 R2 | 全新獨立批次 | 1.000 | 1.000 | 0.000 | **S2 零增量 → 停** | 同上 |

兩者皆有 RED→GREEN→REFACTOR 流程與 fresh-context 代理證據。

## 3. 研究原型與實驗（`research/skillevolve-sg/`）

- 原型：`mes_dag.py`（SQLite DAG、lineage/inspiration 邊、ΔU≤0 節點保留）、`frontier.py`（η1·U+η2·P̂+η3·N）、`fast_loop.py`（最差單例診斷＋獨立驗收）、`slow_loop.py`（五檔整組、child 累積）、`adaptive_hop.py`
- 實驗數字（`experiments/*.json`）：
  - H 校準：H=2 → 慢循環觸發 4 次、17 節點；H=4 → 2 次、13 節點（toy mock）
  - `audit-gate-slow-fire.json`：真實慢循環 U 0 → 1.0（mock router 參數，真實 U/ΔU 與 DAG）
  - `pi-layer-promote.json`：U 0.833 → 1.0（ΔU +0.167，進 archive）
  - `design-2x2.json`：矩陣設計；無 API key，數字刻意留空（未捏造）
- 測試：56 tests → 51 過、5 error。5 個 error 皆為環境問題（未安裝 `streamlit`；靜態測試引用的外部 demo 路徑不存在），非回歸。

## 4. 論文初稿狀態（`paper/`）

`draft.md`（136 行）為設計初稿，明確分開 (A) 機制驗證與 (B) benchmark 增益；沒有 SOTA 宣稱。其摘要自述本機 `qwen2.5:3b` 2×2×2 seeds 對照為**負結果**（四格皆觸頂、旋鈕未實際生效），僅作設計缺陷證據。

## 5. 誠實限制（文件自行標註）

- toy／deterministic mock，**不是 benchmark 結果**
- η=(1.0,0.5,0.25) 與 H=2 只有定性理由、無數值推導
- track-1 小樣本（6/4 題）、無 multi-seed、無誤差棒；強制選擇題換取確定性判分
- 論文 Single-Level 對照同時動 K_max 與 cross-branch 兩個旋鈕，歸因未拆乾淨
- ΔU≤0 節點的 σ 重用機制只在軌道 2 原型驗證過，未在真實 skill 迭代中觸發

## 6. 下一步缺口

1. 多 seed＋真實模型的主迴路量測（目前最大缺口）
2. 2×2 因子設計實際跑滿（需要 API key）
3. 把 5 個環境性 test error 轉為可跳過（skip）條件，讓 56 tests 全綠可重現
