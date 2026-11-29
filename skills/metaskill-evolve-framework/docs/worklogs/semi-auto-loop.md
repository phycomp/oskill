# T1.5 · 半自動迴路（流程定義）

> 把「診斷 → 提議 → 套用 → 驗收 → 保留／丟棄 → 停止」做成可重複流程。框架沒有內建停止開關，以下停止條件是我們自己加的。

## 適用範圍

演化對象是**別的 skill**（本次：`rev-skill`），不改框架 `metaskill-evolve-framework/SKILL.md`。若對象是框架自己，需插入 `writing-skills` 的完整 TDD。

## 六步

| 步驟 | 輸入 | 動作 | 產出 |
|---|---|---|---|
| 1 診斷 | 目標 skill + diagnosis 案例集 | fresh-context 代理逐題作答；`track1/checker.py` 算分；取最低分單一案例（同分按 case_id） | 最差單例 + 指向層級（s / ψ σ α π ε） |
| 2 提議 | 最差單例 + 可借用失敗節點 | 寫出最小修改提議；cross-branch 開時注明 inspiration 來源（含 ΔU≤0） | 提議（改哪些行、 why） |
| 3 套用 | 提議 | 只改目標 skill 的相關行；保留原有 hook 語意 | modified skill |
| 4 驗收 | 獨立的 validation 案例集 | fresh-context 代理作答；确定性 checker 算 U；ΔU = child − parent | U、ΔU、分層 through rate |
| 5 保留／丟棄 | ΔU | ΔU>0 保留並設為新 parent；ΔU≤0 丟棄為 parent 但**持久化**供 σ 重用 | 新 parent 或 rejected node |
| 6 停止 | 停止條件（執行前寫死） | 明確判定是否停；不停則回到步驟 1，換新 independent batch | 停止理由 + 下次起點 |

## 硬性不變量

1. **診斷與驗收批次不相交**（§3.4）。診斷用最差單例，驗收用另一批；不可合併。
2. **U／ΔU 只由確定性 checker 計算**；代理的判斷只出診斷標籤。
3. **ΔU≤0 節點仍寫入工作日誌**供未來 inspiration，不因降權而消失。
4. **停止條件在跑之前寫下**，不在看到結果後補。
5. 每輪都用 **fresh-context 代理**，避免上一輪記憶污染答案。

## 停止條件（本次自訂，任一觸發即停）

- **S1 饱和**：validation U = 1.0 且 REFACTOR 換問法未出現新漏洞。
- **S2 零增量**：在新的 independent validation batch 上 ΔU ≤ 0。
- **S3 預算**：最多 3 輪。

## 產物命名

`docs/worklogs/semi-auto-loop-<target>.md`（執行紀錄）；案例集 `metaskill-evolve-impl/track1/cases-<target>.json`；回應 `responses-<target>-<round>-<arm>.jsonl`。

## 執行紀錄

見 `2026-11-27-rev-skill-semi-auto.md`（兩輪）。
