# T1.3 · 真實 skill 迭代工作日誌

> 度量合約：U = 固定、分層抽樣 validation 案例通過率（確定性斷言）；ΔU = child − parent，同一組案例。判斷只出診斷標籤，不進 U／ΔU。

## 本次

- 日期：2026-11-27
- 試驗對象（哪份 skill，不是框架自己）：`qbit-gate`（自建 skill，allow-list 第 14 行）
- 觸發原因（打了轉的具體症狀）：`SKILL.md:117` 明確指示 3D Bloch/演化改用 `~/薦家/布球/bloch-evolution-viz/app.py`（`panel serve`），但同檔 `:115` 寫「single app」且 3D → PyVista + Panel；父 skill `qbit-viz:12,181` 與 `viz-dboard:99` 都把該 demo 標為 retired；實際 `bloch-evolution-viz/README.md:1-3` 自述 RETIRED，3D 已併入 `qbit-gate-viz/app.py`（該檔 `:29-30,331` 有 `panel`/`pyvista`/`st.iframe`）。`qbit-gate:124` 的 Logic check 還宣稱 "no stale rule remains"。

## 診斷

- 最差單例（case_id / 分數）：`d1` / 0（diagnosis 層 2 題全 0，同分按 case_id 取最小）
- 診斷指向哪一層（s / m 的 ψ σ α π ε 之一）：**s**——目標 skill 的 Streamlit rules 段殘留退役路徑；連帶的 ψ 型自檢（Logic check）沒把「引用路徑有效性」納入範圍。
- 若 diagnosis 為 null → round-robin fallback 到：不適用（diagnosis 非 null）。

## 提議與套用

- 改了哪些檔（五份 m 全改，不是只改一個）：只改試驗對象 `qbit-gate/SKILL.md` 兩行；框架 `SKILL.md` 與 m 五檔未動（L1 _iteration，非 L3）。
  - `:117` → 改為「single integrated app」：3D 在 `qbit-gate-viz/app.py` 的 PyVista + Panel 段（`st.iframe`）；`bloch-evolution-viz/app.py` 標為 retired，不用不列不複製。
  - `:124` → Logic check 日期改 2026-11-27，檢查範圍補上 Streamlit rules 與 demo paths。
- child 是否累積（child k+1 讀 child k 的檔案）：不適用，本次只跑一次迭代（T1.5 才做連續兩輪）。
- 借了哪些 inspiration（含 ΔU≤0 的失敗節點）：無；L1 單分支，未啟用 cross-branch。

## 驗收

- parent U：**0.000**（validation 6 題 0/6； RED 基線 8 題依序為 `B, 否, B, B, B, 否, 否, 否`）
- child U：**1.000**（validation 6 題 6/6； GREEN 回答依序 `A, A, A, 是, 是, 是`）
- ΔU：**+1.000**
- 保留 / 丟棄：**保留**（ΔU > 0）
- 理由（引用上面數字，不要只寫「感覺比較好」）：六題分層 3 題路徑題（v1–v3）與 3 題 Logic check 題（v4–v6）皆從 0 上升到 1；不是只換措辭，REFACTOR 換問法後仍正確。

**writing-skills TDD 對應**

| 階段 | 做了什麼 | 證據 |
|---|---|---|
| RED | 8 個 fresh-context 子代理只看未修正的 `qbit-gate/SKILL.md`，全部踩退役 demo | `responses-qbit-gate-baseline.jsonl` |
| GREEN | 最小修正兩行，6 個新代理重測 | `responses-qbit-gate-green.jsonl` |
| REFACTOR | 換問法探測： open path → `~/薦家/布球/qbit-gate-viz/app.py`；retired 用法 → 「沒有」 | 兩個 fresh-context 代理 |

**取捨**：壓力情境用強制選擇題（A/B、是/否）以利確定性判分，代價是沒取得代理的逐字合理化理由；這是 reference/technique 型技能的修補，不是 discipline 型，故未建完整的 rationalization table。

## 停止

- 停止條件是否觸發：**是**
- 觸發理由：validation U 已達 1.0（饱和），且 REFACTOR 兩個新問法未出現新漏洞；繼續迭代只會在已滿分案例上打轉。
- 下次從哪個節點接（frontier 的 η1U+η2P̂+η3N 該選誰）：child 節點（U=1.0）為 frontier 起點；但本次僅單一代理、6 題、無 multi-seed，不可宣稱通用最優。下一輪應換到 `rev-skill`（掃描第 2 候選：step 9 仍要求「兩個 demo」，step 10 自己把這定義為邏輯錯誤），以考驗跨 skill 的可重複性。
