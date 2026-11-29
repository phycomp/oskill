# T1.4 · H 參數校準（工作日誌）

- 日期：2026-11-26
- 試驗對象：`/home/sam/metaskill-evolve-impl/` 的 deterministic mock（不是真實 benchmark）
- 數據來源：`experiments/calibration-H.json`

## 診斷

- 最差單例：mock 的 training batch 最低分例（見 `main.py` 的 `worst_example`）
- 診斷指向：π（`slow_update` 的 `analyze_component` 從 fast child 的 m.diagnosis 取得）
- null fallback：未使用（mock 明確給了 diagnosis="pi"）

## 提議與套用

- 慢loop 每次整組改五份 m（`propose_all` 保留前版內容並附加 edit）
- child 累積：child k+1 的 parent 是 child k（見 `slow_loop.evolve_children`）
- 借用 inspiration：每次快迭代從 `find_by_tag` 檢索，並寫 inspiration 邊（demo 跑出 4 條）

## 驗收（H=2 vs H=4）

| 指標 | H=2 | H=4 |
|---|---|---|
| 慢循環觸發次數（8 步） | 4 | 2 |
| 總節點數 | 17 | 13 |
| 進 archive（ΔU>0） | 1 | 1 |
| ΔU≤0 留在圖中 | 16 | 12 |
| 最高 U | 0.5 | 0.5 |

- ΔU 定義：child_U − parent_U，在同一 validation batch 上用 deterministic checker 算
- 保留 / 丟棄：只有 ΔU>0 進 archive；其餘留在 G 供 σ 當 inspiration

## 結論（對我的任務而言）

H=2 讓 m 更貼近漂移中的 s，但 P̂ 只有 2 個樣本、變異大；H=4 把觸發減半、P̂ 較穩但可能過期。**這是 mock 上的定性觀察，不是通用最優**——論文只給定性理由、沒有 H=2 的數值推導。搬到真實任務要自己校準。

## 停止

- 停止條件：固定 8 步跑完（mock 沒有內建收斂開關，這是人為設的）
- 下次從哪個節點接：由 frontier 的 η1·U+η2·P̂+η3·N 選；目前 η=(1.0,0.5,0.25) 是論文預設、未校準
