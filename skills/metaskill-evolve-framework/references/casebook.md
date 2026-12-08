# MetaSkill-Evolve · 案例庫

> 主题 Skill 的案例是「論文／第三方實際做了什麼」，不是某個人的傳記。每張卡六欄；封存件 H1–H5 的核心結論不寫在這裡。

## C01 · 2026 · 把改進程序做成五份 SKILL.md

- **处境**：既有 self-improvement 系統（EvoSkill、GEPA、SkillWeaver）都有 analyze→propose→evolve，但改進規則是所有分支共用、寫死在 scaffold 裡。作者面臨的選擇是為慢循環另寫一套 optimizer，還是讓改進規則也變成 skill 檔。
- **框架做了什麼**：把 m 拆成 ψ/σ/α/π/ε 五份與 task skill 完全同格式的 SKILL.md，掛在每個 branch 上；同一個五代理管線 recursively 作用於它们。代價是「有界的一層遞迴」，不是無限自我修改。
- **框架怎麼解釋**：「each component of m is a Markdown skill file identical in format to a task skill, so the same five-agent pipeline ... is applied recursively to refine m itself, closing the self-improvement loop on the very operator that performs it」
- **後來**：五個 agent 共用 frozen Gemma-4 31B、無微調；兩個 QA benchmark 上慢循環各有額外增益。但外部 Skill∞（2610.35434）直接點名：被進化的是 m 的**內容**，五代理的角色與接線仍固定。
- **可以類比到**：任何「最佳化器本身是否也該被最佳化」的設計取捨；何時該用同一套表示而不是第二套語言。
- **出处**：https://arxiv.org/abs/2607.05297 §1、§3.2 · 可信度：一手（論文原文）；Skill∞ 批評為二手交叉印證

## C02 · 2026 · 用 SQLite DAG 記住每一次失敗的編輯

- **处境**：greedy / fixed beam 會丟掉當下被降權的 lineage，也無法跨分支檢索或追溯 provenance。
- **框架做了什麼**：每次評估過的 branch state 寫成 DAG 節點（s,m,U,ΔU,φ + selection counter），分 lineage 與 inspiration 兩種邊，皆由早指向晚故無環。只有 ΔU>0 進 archive；ΔU≤0 仍寫入圖讓 σ 日後當 inspiration。
- **框架怎麼解釋**：「Persisting G rather than keeping a fixed-size beam lets us revisit previously deprioritised lineages, supports cross-branch retrieval, and preserves full provenance for any final node.」
- **後來**：失敗的編輯不是垃圾而是線索。外部 SkillNEO（2610.20926，作者零重疊）採 non-elitist 保留低分版本，與本文「ΔU≤0 不進 archive 但仍留在圖」形成可對照的兩種取捨。
- **可以類比到**：除錯時要不要保留失敗的 patch；搜尋系統要不要保留被降權的候選。
- **出处**：https://arxiv.org/abs/2607.05297 §3.3；SkillNEO 見 https://arxiv.org/abs/2610.20926 · 可信度：一手

## C03 · 2026 · frontier 三項分數對應三種 greedy 失效

- **处境**：只按 U(s) 挑 parent 會鎖在停滯的高分點；只按近期增益會被單 child 噪聲帶偏；不設冷卻會塌縮到單一 lineage。
- **框架做了什麼**：v* = argmax[η1·U_v + η2·P̂_v + η3·N_v]，N_v=1/(1+times_selected_v)；明確「不按 lineage 過濾，多樣性是分數的性質，不是結構約束」。
- **框架怎麼解釋**：三項分別對應 exploitation、trajectory quality、visitation cooling；任一項設 0 就重現對應失效模式。
- **後來**：η=(1.0,0.5,0.25) 只給了定性理由，沒有數值推導或消融——這是公開材料裡的空白，不是我替它補的解釋。
- **可以類比到**：任何需要在「當下最好」與「還能長」之間分配預算的選擇問題；UCB 的探索項是同構做法。
- **出处**：https://arxiv.org/abs/2607.05297 §3.3 · 可信度：一手

## C04 · 2026 · 把 H 個後代重寫成合成失敗軌跡

- **处境**：快循環吃單例診斷，慢循環要吃聚合趨勢；兩個時間尺度如果各寫一套 prompt，改進程序就分裂成兩套語言。
- **框架做了什麼**：把 H 個後代的 tags、diagnoses、outcomes 加 P̂ 重寫成一個 synthetic meta-failure trace f_m，讓同一個 Analyzer prompt 服務快、慢兩個尺度。Analyzer 只指出 ψ/σ/α/π/ε 中最該負責的單一元件。
- **框架怎麼解釋**：「trading reactivity for stability」——每次快迭代都改 m 會讓它被單一例子的噪聲帶走，但改得太少又會落後於已經漂移的 s。
- **後來**：H=2 為預設。子代理找不到任何材料解釋「為什麼是 2 而不是別的」，也找不到 η 數值的推導——如實留白。
- **可以類比到**：把多筆觀測摘要成一個可被同一個診斷器讀的案例；兩種頻率的回饋如何共用一套語言。
- **出处**：https://arxiv.org/abs/2607.05297 §3.5、§4.4 · 可信度：一手

## C05 · 2026 · 診斷只指一個，編輯整組做且 child 累積

- **处境**：如果只改 Analyzer 指出的那一個 meta 檔，π 的新假設可能和 ψ 的舊 tag 詞表不一致；如果 K_m 個 child 各自獨立改一個檔再平均，改動會被抹平。
- **框架做了什麼**：Proposer 依次對五個檔都出提議，Evolver 平行套用（一檔案一 worker）；child k+1 讀的是 child k 剛寫入的檔案，不是 parent 的。null／任務技能診斷時對五元件 round-robin fallback，慢循環永不中止。
- **框架怎麼解釋**：「preserving cross-component coherence; for instance, a π edit assuming a finer tag vocabulary is co-applied with the matching ψ edit」；「a moving target drives incremental refinement rather than K_m independent overwrites that average back to the parent.」
- **後來**：Table 3 顯示五個 typed 元件缺一不可，沒有任何單一消融追平完整系統——但主導元件隨 domain 翻轉，不該背一個固定排行榜。
- **可以類比到**：改資料庫 schema 時要不要連帶改所有 consumer；多人協作時版本是累積還是各自從主分支覆寫。
- **出处**：https://arxiv.org/abs/2607.05297 §3.5、Algorithm 2、Table 3 · 可信度：一手

## C06 · 2026 · 用四條件階梯把功勞拆開，而不是只報總分

- **处境**：新框架最容易被引用的方式是「總分 +X」；但如果增益其實來自單層 skill evolution 或跨分支分享，框架本身就沒有功勞。
- **框架做了什麼**：做 No-Skill → Static skill → Single-Level（凍結慢循環）→ Ours 四條件階梯，再加七行元件消融、H sweep、split ratio sweep。
- **框架怎麼解釋**：「each design choice (adding a skill, evolving it, then evolving the procedure that evolves it) pays off independently」
- **後來**：兩個 QA benchmark 上四條件單調上升；ALFWorld 上 static skill 反而低於 No-Skill、單層只回到 baseline——這個反例讓「慢循環才是 saturation 後的槓桿」變得可見。但外部批評指出 Single-Level 對照同時動了 K_max 與 cross-branch，所以「功勞拆開」這件事本身也還沒拆乾淨。
- **可以類比到**：任何聲稱「新方法有效」的實驗設計；看到 +X 點時先問對照組動了幾個旋鈕。
- **出处**：https://arxiv.org/abs/2607.05297 §4.2、§4.3、Table 1/3；批評見 `references/research/04-external-views.md` · 可信度：一手 + 二手交叉印證

## C07 · 2026 · 外部指出基線混淆，歸因不乾淨

- **处境**：論文把 Single-Level 與 Ours 的差距歸給 meta-skill adaptation，但 Single-Level 對照同時把 child budget 上限設為 1、並關掉跨分支分享。
- **框架做了什麼**（這裡「框架」指外部評論者）：alphaXiv 平台 AI、Pith AI referee（grok-4.5）、DeepRead 中文深度筆記三個獨立來源各自指出同一點：這是 confounded comparison，不是乾淨的元件歸因。
- **框架怎麼解釋**：alphaXiv 原文指出作者把 OfficeQA 差異歸給 meta-skill，但所述基線也同時設了 max child budget=1 且停用 cross-branch sharing。
- **後來**：截至 2026-11-26 未見作者公開回應或 v2。此批評不否認總增益，只否認「增益來自慢循環」的乾淨歸因。
- **可以類比到**：讀任何消融表時，先檢查每一行是否只動一個變因；自己的實驗設計也一樣。
- **出处**：https://www.alphaxiv.org/abs/2607.05297 ；Pith AI referee、DeepRead 筆記見 `references/research/04-external-views.md` · 可信度：二手交叉印證（三個獨立來源）；alphaXiv 本身是平台 AI 生成，不是署名人類審稿

## C08 · 2026 · 第三方 $0 複現提出 backbone 邊際遞減假說

- **处境**：论文用單一 frozen Gemma-4 31B、三个 curated benchmark，沒有開源程式碼、沒有成本數字，外部很難判斷結論有多依賴模型強度。
- **框架做了什麼**（這裡指第三方）：`loversky02/metaskill-evolve` 用 mock/proxy backbone 完成 M1–M5 的 $0 重現，33 tests green，並提出論文沒做的角度： backbone 越強，meta-loop 的邊際價值遞減。
- **框架怎麼解釋**：第三方自註「these are toy numbers that verify the mechanism, not benchmark results」——這是假說，不是實證反駁。
- **後來**：同組後續 MGM（arXiv:2608.07645）有 project page 與官方 GitHub、也有理論結果；相較之下本文沒有 code、沒有理論。這是環境證據，不是任何人明說的批評。
- **可以類比到**：判斷「昂貴機制是否只對弱模型有用」；辨識 toy 驗證與 benchmark 結果的差別。
- **出处**：https://github.com/loversky02/metaskill-evolve ；https://arxiv.org/abs/2608.07645 · 可信度：一手（讀到原始 README 與 arXiv）；結論本身為單一二手假說

## 本機實作案例（2026-11-27 · 本機自建，非論文内容）

> 以下不是論文或第三方的說法，是本機把框架套在兩個真實 skill 上的執行紀錄；來源是可回查的工作日誌。

## C09 · 2026 · 真實 skill 迭代：qbit-gate 從 0/6 到 6/6

- **处境**：`qbit-gate/SKILL.md` 的 Streamlit rules 段仍指向退役的 `bloch-evolution-viz/app.py`，同檔又稱「single app」；其 Logic check 還宣稱 "no stale rule remains"。這是 s 層的規則殘留，不是 m 層缺陷。
- **框架做了什麼**：fresh-context 代理只看未修正的 SKILL.md 作答 8 題 RED 基線，全部踩到退役路徑；最小修正兩行後以 6 題分層 validation 重測（3 題路徑題＋3 題 Logic check 題）。
- **框架怎麼解釋**：診斷取最差單例（`d1`，同分按 case_id），指向 s；ΔU>0 才保留。U 的定義固定為案例通過率，代理判斷只出診斷標籤。
- **後來**：parent U=0.000 → child U=1.000（ΔU=+1.000），保留；validation 饱和且 REFACTOR 換問法無新漏洞 → 停止。限制：單一代理、6 題、無 multi-seed，不可宣稱通用最優。
- **可以類比到**：文件引用的路徑失效但「自檢」聲稱乾淨時，先修引用、再把「路徑有效性」納入自檢範圍。
- **出处**：`docs/worklogs/2026-11-27-qbit-gate-real-iteration.md` · 可信度：一手（本機執行紀錄）

## C10 · 2026 · 半自動兩輪：rev-skill +0.750 後零增量即停

- **处境**：`rev-skill/SKILL.md` 的 step 9 仍要求「兩個 demo」，而同檔 step 10 自己把這種過時條目定義為邏輯錯誤——族跡規則壓過了抽象規則。
- **框架做了什麼**：依 `semi-auto-loop.md` 六步跑兩輪；停止條件 S1–S3 在執行前寫死。R1 診斷批次 2 題（U=0/2）→ 修 `:91` 與 `:150` → 新 validation-r1 4 題驗收。R2 不重跑診斷，改用全新不相交批次驗收。
- **框架怎麼解釋**：診斷與驗收批次不相交；每輪 fresh-context；ΔU≤0 節點仍持久化供 σ 重用（R2 為 ΔU=0，保留但無增益）。
- **後來**：R1 parent 0.250 → child 1.000（ΔU=+0.750）保留；R2 在新批次上 4/4、ΔU=0 → S2 觸發停止。限制：同一 skill、同一代理族群、小樣本、無誤差棒。
- **可以類比到**：改了技能後用「全新的驗收題」再測一輪；沒有新證據就停，不在滿分案例上打轉。
- **出处**：`docs/worklogs/2026-11-27-rev-skill-semi-auto.md`、`docs/worklogs/semi-auto-loop.md` · 可信度：一手（本機執行紀錄）
