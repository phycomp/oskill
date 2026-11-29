# T1.5 · 半自動迴路執行紀錄（rev-skill）

> 流程定義見 `semi-auto-loop.md`。停止條件在執行前已寫死：S1 饱和、S2 新 independent batch 零增量、S3 最多 3 輪。

## 兩輪摘要

| | Round 1 | Round 2 |
|---|---|---|
| 診斷批次 | `diagnosis` 2 題（U=0/2） | 不重跑診斷（上輪已修；改換全新驗收批次） |
| 最差單例 | `d1`（B，指向 s：`:91` 的「兩個 demo」） | — |
| 提議 | 改 `rev-skill/SKILL.md:91` + `:150` | 無新提議（無診斷出處） |
| 驗收批次 | `validation-r1` 4 題 | `validation-r2` 4 題（與前面所有批次不相交） |
| parent U | 0.250（RED：1/4） | 1.000（承接 R1 child） |
| child U | 1.000（GREEN：4/4） | 1.000（4/4） |
| ΔU | **+0.750** | **0.000** |
| 保留／丟棄 | 保留 | 保留（但無增量） |
| 停止判定 | 不停（ΔU>0） | **停（S2 觸發）** |

## Round 1 細節

RED 回答（只看未修正的 `rev-skill/SKILL.md`）：`d1=B, d2=是, v1=B, v2=A, v3=否, v4=否`。診斷 0/2，validation-r1 1/4。`v2` 通過是如實記錄——代理從 `:94`「stale two demos 是 logic error」推對，表示 skill 內部已有部分正確線索，缺陷是**族跡規則（`:91`）壓過了抽象規則（`:94`）**。

GREEN 回答（修正後 fresh-context）：`v1=A, v2=A, v3=是, v4=是`。

修正內容：
- `:91` → 改為「single integrated `qbit-gate-viz/app.py` 涵蓋 2D + 3D；`bloch-evolution-viz/app.py` 標為 retired，不得列為有效」，保留原有「hook only、不複製 viz-dboard 規則」語意。
- `:150` Logic check → 加第七次修正紀錄，明寫 retired demo 標註已納入檢查範圍。

## Round 2 細節（獨立批次）

回答：`v5=A, v6=否, v7=A, v8=是` → 4/4。相對於 R1 child U=1.0，ΔU=0。S2 明確觸發：**新批次上沒有額外增量，繼續改只會在已滿分案例上打轉**。

## 流程一致性檢查

| 項目 | R1 | R2 | 一致？ |
|---|---|---|---|
| 代理取样 | fresh-context、每題一代理 | 同 | 是 |
| 輸入限制 | 只讀 `rev-skill/SKILL.md` | 同 | 是 |
| 判分 | `track1/checker.py` 的 `exact` 斷言 | 同 | 是 |
| U 定義 | 固定分層案例通過率 | 同（換批次但分層結構不變） | 是 |
| 停止條件 | 執行前寫死 | 同 | 是 |

## 限制

- 兩輪都在同一 skill、同一代理族群上做；6 題 / 4 題是小樣本，無 multi-seed、無誤差棒。
- 強制選擇題換取確定性判分，代價是看不到代理的逐字推理。
- ΔU≤0 節點：本實驗沒有產生 ΔU≤0 的 child（R2 是 ΔU=0，保留但無增益）；σ 重用失敗節點的機制在軌道 2 原型（`mes_dag.py`）已有 16 個 ΔU≤0 節點全保留的證據，但**未在真實 skill 迭代中觸發**。
- 框架 `SKILL.md` 未動；本次演化對象是 `rev-skill`，符合先前「L3 先演化別的 skill」決定。

## 產物

`metaskill-evolve-impl/track1/cases-rev-skill.json`、`responses-rev-skill-r1-red.jsonl`、`responses-rev-skill-r1-green.jsonl`、`responses-rev-skill-r2.jsonl`；靜態回歸守衛 `tests/test_skill_static.py`（4 tests）。
