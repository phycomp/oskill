# MetaSkill-Evolve · 原話庫

> 主题 Skill 的「聲音」＝論文作者寫下的原句與外部評論者的原句，按場合分。全部保留原文語言，附中文大意。
> 每段都已用 https://arxiv.org/html/2607.05297v1 核對；HTML 版的斜體標記插在字中間，引文已去掉標記。
> 封存件 H1 的關鍵句（Appendix G 的 "+2.0/+4.3/+2.5" 與 "validation split must be large enough"）不收進來。

## 寫作時 · 提出命題（§1, Abstract）

> "Yet such self-evolution remains *non-recursive*: it improves only the task skill (*what* the agent does) while the improvement procedure (*how* it improves) is authored once and held fixed." —— arXiv:2607.05297, §1（2026）

（中文大意：既有自我改進只改任務技能「做什麼」，改進程序「怎麼改」只寫一次就固定，所以不是遞迴的。）

> "Can the improvement procedure itself be evolved as a first-class object alongside the task skills it produces, using the same agentic pipeline?" —— arXiv:2607.05297, §1, Research Question（2026）

（中文大意：能不能用同一條代理管線，把改進程序本身當成一等物件來演化？）

## 寫作時 · 解釋架構（§1）

> "Crucially, this adds no architectural component: each component of m is a Markdown skill file identical in format to a task skill, so the *same* five-agent pipeline (Analyzer, Retriever, Allocator, Proposer, Evolver) that rewrites s is applied recursively to refine m itself, closing the self-improvement loop on the very operator that performs it." —— arXiv:2607.05297, §1（2026）

（中文大意：關鍵是沒有增加新架構元件——m 的每個部件都是與任務技能同格式的 Markdown 檔，所以同一條五代理管線递归地改 m 自己，把改進迴路閉合在執行改進的那個算子身上。）

## 寫作時 · 解釋搜尋狀態（§3.3）

> "Persisting G rather than keeping a fixed-size beam lets us revisit previously deprioritised lineages, supports cross-branch retrieval, and preserves full provenance for any final node." —— arXiv:2607.05297, §3.3（2026）

（中文大意：把圖持久化而不是用固定大小的 beam，才能回訪被降權的 lineage、支援跨分支檢索、並為任何最終節點保留完整來源。）

## 寫作時 · 解釋快循環取樣（§3.4）

> "We then score s_v on the training batch and take its *worst-scoring* example as the diagnostic target: a deliberately high-signal choice, hedged against outliers because each resulting edit is judged by its validation gain ΔU_v rather than by that single training case." —— arXiv:2607.05297, §3.4（2026）

（中文大意：取訓練批次裡分數最差的例子當診斷目標，這是刻意的高信號選擇；用驗證增益 ΔU 而不是那個單例來裁判每個編輯，藉此對沖離群值。）

## 寫作時 · 解釋慢循環（§3.5）

> "Updating m at every iteration would expose the meta-skill to the same single-example noise that drives task-skill evolution. The slow loop instead fires once every H fast iterations and aggregates over that horizon, trading reactivity for stability." —— arXiv:2607.05297, §3.5（2026）

（中文大意：每次迭代都改 m 會讓後設技能吃到和快循環一樣的單例噪聲；慢循環改成每 H 次快迭代才觸發一次並聚合，用反應速度換穩定。）

> "We fold P̂ together with the tags, diagnoses, and outcomes of that window into a synthetic *meta-failure trace* f_m: the improvement history reshaped to look like one failing training example, so that a single Analyzer prompt serves both timescales." —— arXiv:2607.05297, §3.5（2026）

（中文大意：把 P̂ 和窗口內的 tags、診斷、結果摺成一個合成後設失敗軌跡——讓改善歷史看起來像一筆失敗訓練例，好讓同一個 Analyzer prompt 服務兩個時間尺度。）

## 寫作時 · 解釋一致性保護（§3.5）

> "Whole-m rewrite. Each child edits *all* five meta-skill files in one step (Proposer sequential, Evolvers parallel), preserving cross-component coherence; for instance, a π edit assuming a finer tag vocabulary is co-applied with the matching ψ edit." —— arXiv:2607.05297, §3.5（2026）

（中文大意：每個 child 一步改完五個後設技能檔，保持跨元件一致性；例如 π 假設了更細的 tag 詞表，就把對應的 ψ 修改一起套用。）

> "Accumulating children. Child k+1 reads the files as written by child k, not by the parent; this moving target drives incremental refinement rather than K_m independent overwrites that average back to the parent." —— arXiv:2607.05297, §3.5（2026）

（中文大意：child k+1 讀的是 child k 剛寫的檔案而不是 parent 的；這個移動靶心促使逐步精煉，而不是 K_m 次獨立覆寫平均回原點。）

## 被質疑時 · 作者對 H 的取捨（§4.4）

> "Firing the slow loop too often exposes the meta-skill to the single-example noise that aggregating over H is meant to filter; firing it too rarely lets the meta-skill go stale relative to the drifting task skill, so its broader rewrites land on edits the fast loop has already moved past and overwrite productive changes." —— arXiv:2607.05297, §4.4（2026）

（中文大意：太常觸發會吃到 H 本來要濾掉的單例噪聲；太少觸發會讓後設技能相對漂移的任務技能過期，大改動打到快循環已經走過的編輯上、覆蓋掉有生產力的改動。）

## 别人說他的 · 外部批評

> "The authors attribute the OfficeQA difference to meta-skill adaptation. However, the stated Single-Level baseline also sets the maximum child budget to one and disables cross-branch sharing." —— alphaXiv AI Overview（平台 AI 生成，非署名人類評論），https://www.alphaxiv.org/abs/2607.05297（2026）

（中文大意：作者把 OfficeQA 的差異歸給後設技能調適，但所述的單層基線同時把 child 預算上限設為一、並關掉跨分支分享——所以歸因不乾淨。）

> "these are toy numbers that verify the mechanism, not benchmark results" —— https://github.com/loversky02/metaskill-evolve README（第三方 $0 重現，2026）

（中文大意：第三方重現者自註那些數字只是驗證機制，不是 benchmark 結果。）
