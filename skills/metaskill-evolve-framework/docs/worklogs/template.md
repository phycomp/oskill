# 工作日誌模板

> 兩軌共用的度量：U = 固定、分層抽樣 validation 案例的通過率（deterministic checker）；ΔU = child 減 parent 在同一組案例的差。LLM judge 只出診斷標籤，不進 U／ΔU。

## 本次

- 日期：
- 試驗對象（哪份 skill，不是框架自己）：
- 觸發原因（打了轉的具體症狀）：

## 診斷

- 最差單例（case_id / 分數）：
- 診斷指向哪一層（s / m 的 ψ σ α π ε 之一）：
- 若 diagnosis 為 null → round-robin fallback 到：

## 提議與套用

- 改了哪些檔（五份 m 全改，不是只改一個）：
- child 是否累積（child k+1 讀 child k 的檔案）：
- 借了哪些 inspiration（含 ΔU≤0 的失敗節點）：

## 驗收

- parent U：
- child U：
- ΔU：
- 保留 / 丟棄：
- 理由（引用上面數字，不要只寫「感覺比較好」）：

## 停止

- 停止條件是否觸發：
- 觸發理由：
- 下次從哪個節點接（frontier 的 η1U+η2P̂+η3N 該選誰）：
