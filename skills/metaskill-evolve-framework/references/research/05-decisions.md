# 05 · 設計決策與行動（ past-tense 敘事）

來源：arXiv:2607.05297v1 全文與附錄（https://arxiv.org/html/2607.05297v1 ），均為一手。每件事寫成「當時有別的選擇，最後怎麼做、為什麼、事後數據怎樣」。Mark [封存-Hn] 的條目細節留在 holdout.md，不進最終 Skill。

## D1 · 把「怎麼改」做成五個 Markdown 技能檔，而不是寫死在程式裡

- **處境**：既有 self-improvement 系統（EvoSkill、GEPA、SkillWeaver）都有 analyze→propose→evolve 迴圈，但改進規則本身是所有分支共用、寫死在 scaffold 裡的。作者面臨的選擇是：為慢循環另寫一套 optimizer 程式，還是讓改進規則也變成 skill 檔。
- **做了什麼**：把 m 拆成五個與 task skill 完全同格式的 SKILL.md（ψ/σ/α/π/ε），掛在每個 branch 上；同一個五 agent pipeline  recursively 作用於它们。
- **作者怎麼解釋**："each component of m is a Markdown skill file identical in format to a task skill, so the same five-agent pipeline ... is applied recursively to refine m itself, closing the self-improvement loop on the very operator that performs it"（§1）。代價是「有界的一層遞迴」，不是無限自我修改。
- **後來**：五個 agent 共用 frozen Gemma-4 31B，沒有額外模型或目標；主結果三題全面優於單層演化。
- **出处**：§1、§3.2、§5 · 可信度：一手
- **可類比到**：任何「最佳化器本身是否也該被最佳化」的設計取捨。

## D2 · 用 SQLite DAG 保存完整搜尋歷史，而不是固定 beam

- **處境**：greedy/beam 搜尋會丟掉當下被降權的 lineage，也無法做跨分支檢索與 provenance 追溯。
- **做了什麼**：把每次評估過的 branch state 寫成 DAG 節點，分 lineage 邊與 inspiration 邊；只有 ΔU>0 進 archive。
- **關鍵取捨**：ΔU≤0 的 child 不當 parent，但**仍寫入圖**，讓 σ 日後能拿它當 inspiration——失敗的編輯不是垃圾，是線索。
- **作者怎麼解釋**："Persisting G rather than keeping a fixed-size beam lets us revisit previously deprioritised lineages, supports cross-branch retrieval, and preserves full provenance for any final node."（§3.3）
- **後來**：ALFWorld 的 +1.92 全部來自跨分支轉移；沒有 DAG 就沒有這個增益。
- **出处**：§3.3、Table 3 · 可信度：一手

## D3 · Frontier 用三項分數，而不是只挑 U 最高

- **處境**：只按 U(s) 挑 parent 會鎖在停滯的高分點；只按近期增益挑會被單 child 噪聲帶偏；不設冷卻會塌縮到一條 lineage。
- **做了什麼**：η1·U_v + η2·P̂_v + η3·N_v，N_v=1/(1+times_selected_v)。明確「不按 lineage 過濾，多樣性是分數的性質」。
- **作者怎麼解釋**：三項分别對應 exploitation、trajectory quality、visitation cooling；任一项設 0 就会重現對應失效模式（§3.3）。
- **後來**：Alpha 消融证明，即使有這三項，若 α 凍結在 K=2，OfficeQA 從 55.32 掉到 35.58——分數設計與預算分配是兩件事。
- **出处**：§3.3、Table 3 · 可信度：一手

## D4 · 拿「最差的那一個訓練例子」當診斷目標，而不是平均失敗

- **處境**：自動改 skill 時要選一個例子來驅動診斷。選平均/多數失敗信號弱；選單一例子有離群值風險。
- **做了什麼**：取 training batch 中分數最低的單一例子 f，並用 validation 的 ΔU 當最終裁判來對沖離群風險。
- **作者怎麼解釋**："a deliberately high-signal choice, hedged against outliers because each resulting edit is judged by its validation gain ΔU_v rather than by that single training case."（§3.4）
- **後來**：每個 child 都要在 D_val 上評分才提交；這是「用高信號輸入 + 獨立裁判」的組合，而非二選一。
- **出处**：§3.4、Algorithm 1 · 可信度：一手
- **可類比到**：除錯時該看平均錯誤還是最具體的那個崩潰案例。

## D5 · 慢循環每 H 次才跑一次，而不是每次都改 meta

- **處境**：每次快迭代都改 m 會讓它被單一例子的噪聲帶走；改得太少又會落後於已經漂移的 s。
- **做了什麼**：聚合最近 H 個後代的 ΔU 成 P̂，重寫成 synthetic meta-failure trace；H=2 為預設。
- **作者怎麼解釋**："trading reactivity for stability"；"Updating m at every iteration would expose the meta-skill to the same single-example noise that drives task-skill evolution."（§3.5）
- **後來 [封存-H2]**：H 從 2 拉到 8（固定三次 meta-update）時 OfficeQA 48.94→41.35→39.84，其餘兩題在 H=4 前近乎平坦；最密集的排程反而最好。數值與完整曲線不進 Skill。
- **出处**：§3.5、§4.4、Table 2 · 可信度：一手

## D6 · 慢循環一次重寫全部五個 meta 檔案，而且 child 是累積的

- **處境**：如果 K_m 個 child 各自獨立改一個檔案再平均，會把改動抹平；如果只改 Analyzer 指出的那個檔案，π 的新假設可能和 ψ 的舊 tag 詞表不一致。
- **做了什麼**：Analyzer 只指出最該負責的單一元件（null/任務技能診斷時 round-robin fallback），但 Proposer 依次對五個檔案都出提議，Evolver 平行套用；child k+1 讀 child k 剛寫的檔案。
- **作者怎麼解釋**："preserving cross-component coherence; for instance, a π edit assuming a finer tag vocabulary is co-applied with the matching ψ edit"；"a moving target drives incremental refinement rather than K_m independent overwrites that average back to the parent."（§3.5）
- **後來**：五個元件缺一不可（Table 3 沒有任何單一消融追平完整系統）。
- **出处**：§3.5、Algorithm 2、Table 3 · 可信度：一手

## D7 · 在高基線任務上，選擇擴大驗證集而不是擴大訓練集

- **處境 [封存-H1]**：ALFWorld 的 backbone 已解掉 92.31%，驗證集裡幾乎沒有失敗軌跡，Analyzer 沒有東西可診斷，慢循環退化成 no-op。作者可以加訓練資料，也可以加驗證資料。
- **做了什麼**：把 val ratio 從 0.10 提到 0.25；在三個 train ratio 下分別提升 +2.0 / +4.3 / +2.5 點（數值封存）。
- **作者怎麼解釋**："on saturated benchmarks the validation split must be large enough to expose failures; otherwise the evolution loop has nothing to learn from and cannot improve."（Appendix G）
- **對照**：training-ratio sweep（0.05→0.15）只有溫和增益，ALFWorld 87.7→88.7→90.6，其餘兩題在噪聲內。
- **出处**：Appendix G, Table 4/5 · 可信度：一手
- **可類比到**：當系統已經很強時，下一步該買更多資料還是更多「能暴露失敗的評測」。

## D8 · 讓跨分支分享保持適度，而不是fully open

- **處境 [封存-H3]**：跨分支 inspiration 能轉移可重用子技能，但也可能引來結構不同失敗的無關線索。
- **做了什麼**：p_cross=0.2、L_same=3、L_cross=2，3× 超取後由 LLM rerank；並另做「no cross-branch」對照。
- **後來 [封存-H3]**：ALFWorld 上移除跨分支檢索後，準確率恰好回到 Single-Level 的 92.31；QA 題上適度分享一致地改善，過度檢索則引入噪聲（Appendix D）。具體數值不進 Skill。
- **出处**：Appendix D、Table 3 · 可信度：一手

## D9 · 把功勞拆開歸因，而不是只報一個總分

- **處境**：一個新框架最容易被引用的方式是「總分 +X」；作者需要證明每一層設計都獨立付費。
- **做了什麼**：四條件階梯（No-Skill → Static → Single-Level → Ours）＋七行元件消融＋H sweep＋split ratio sweep。
- **後來**：兩個 QA benchmark 上四條件單調上升；ALFWorld 上靜態技能反而 −1.93、單層進化只回到 baseline，讓「慢循環/跨分支才是 saturation 後的槓桿」這個結論變得可見。
- **作者怎麼解釋**："each design choice (adding a skill, evolving it, then evolving the procedure that evolves it) pays off independently"（§4.2）。
- **出处**：§4.2、§4.3、Table 1/3 · 可信度：一手

## 和先验不一样的地方

- **推翻**：D1 顯示改進程序可以完全用同一種 Markdown 表示，不需要第二套 optimizer 語言。**標：推翻**
- **加深**：D3 把「選 parent」從一個啟發式變成三個可單獨 ablate 的失效防護。**標：加深**
- **加深**：D4 的「最差單例 + 獨立驗證裁判」是我原本沒預期到的組合。**標：加深**
- **新增**：D6 的「診斷只指一個元件，但編輯一次改五個」是反直覺的設計。**標：新增**
- **新增**：D7 把「 saturated 時缺的是失敗樣本而非資料量」變成可測量的結論。**標：新增**
- **新增**：D8 顯示跨分支轉移的收益可以是某個 benchmark 的全部增益，過量又會變成噪聲。**標：新增**
