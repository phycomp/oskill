# 04 · MetaSkill-Evolve 的外部評價、批評與引用情況

> 調研截止日：2026-11-26。目標論文：arXiv:2607.05297《MetaSkill-Evolve: Recursive Self-Improvement of LLM Agents via Two-Timescale Meta-Skill Evolution》(2026-07-06, Zefeng Wang 等, LMU Munich / CUHK)。
> 先讀過 `00-prior.md`；本檔刻意找與先驗**不同**的東西，尤其是負面評價與爭議。
>
> 可信度標記約定：
> - **一手**：論文原文、官方倉庫/專案頁、平台上面的原始貼文或原始引用記錄（我讀到當事人/原始載體）。
> - **二手交叉印證**：兩個以上獨立來源講同一件事，但我沒讀到原始載體。
> - **单一二手**：只有一個間接來源轉述。
> - **未证实**：推測、單一匿名說法、或無法追溯到原文。
>
> 歸屬標記：**【作者說】**／**【別人說他的】**／**【我推斷的】**。

## 調研狀態

邊查邊寫，已於 2026-11-26 完成收尾。共讀到 10 個主要來源 + 5 個次要來源；批評主要集中在「基線歸因混淆」「無變異性證據」「recursive 名過其實」三處。

## 1. alphaXiv：AI 生成的 critique（最早找到的一处外部批評）

來源：https://www.alphaxiv.org/abs/2607.05297 （alphaXiv 論文頁「AI Overview」區塊，**平台 AI 生成**，不是署名的人類評論；頁面 Discussion 區在抓取時為空，只有「Comment」輸入框，沒有貼文）。可信度：**一手**（我直接讀到 alphaXiv 頁面原文；但內容本身是平台 AI 總結，不是人類審稿意見，因此「有人批評」這件事只能算**單一二手／平台自動生成**）。

- **【別人說他的】**alphaXiv 明確指出主實驗的基線混淆（原文可查）：「The authors attribute the OfficeQA difference to meta-skill adaptation. However, the stated Single-Level baseline also sets the maximum child budget to one and disables cross-branch sharing. The comparison therefore supports the full meta-enabled recipe over that baseline. It does not cleanly isolate recursive meta-skill rewriting alone.」
  - 白話：作者把 OfficeQA 的 +6.38 歸因於 meta-skill 適應，但 Single-Level 基線同時把 child budget 上限設為 1、且關掉 cross-branch sharing，所以這是在比「整套 meta-enabled 配方」對「閹割版 fast loop」，不是乾淨地隔離「遞迴重寫 meta-skill」的單獨效果。**這是對論文 §4.2 歸因的最直接外部質疑。**
- **【別人說他的】**alphaXiv 對消融也加了限定語（原文可查）：「These are ablation results within this setup, not proof that either role alone causes all gains.」以及「In the QA ablations, every tested component removal scores below the full system, but the most consequential role differs by task」。
- **【別人說他的】**alphaXiv 指出 Evolver 沒有獨立消融（原文可查）：「The Evolver always executes, so it has no separate ablation row.」——與論文 §4.3 自述一致，但被外部明确列為評估缺口。
- **【別人說他的】**alphaXiv 對「無需額外模型/objective」的說法加了限定（原文可查）：「That is a claim about the architecture, not about using fewer calls or less compute.」——暗示論文沒報告成本/計算量，卻容易被讀成「更省」。
- **【別人說他的】**alphaXiv 轉述作者自己的定位（原文可查）：「The authors describe this as bounded, one-level recursion, not an infinitely self-redesigning system.」——即作者自己限制遞迴深度，不是無限自我改造。此點需回到論文原文核實，見 §5。
- **矛盾記錄**：alphaXiv 頁面底顯示 **「962 views 37 citations」**；而 websearch 回傳的 arXiv 索引摘要寫 **「0 citations」**。兩者直接衝突，**不調和**，見 §6。

## 2. Pith：AI referee（grok-4.5）的結構化審稿 —— 批評最系統的一處

來源：https://pith.science/paper/2607.05297 。可信度：**一手**（直接抓到 Pith 頁面原文）。但頁面自己聲明「This review was written by an AI. No human expert has reviewed this paper yet.」——所以它**不是**人類社群共識，只是一份公開、可查的 AI 審稿意見。Pith 給的 verdict（原文可查）：「Solid systems paper on recursive skill evolution; the main Single-Level baseline confounds meta-updates with adaptive K and cross-branch, so the headline +6–8 pts cannot yet be pinned on evolving m alone.」

- **【別人說他的】Major objection 1（歸因混淆，與 alphaXiv 獨立地講同一件事）**：§4.1 的 Single-Level 同時做三件事——凍結慢環、`K_max=1`、關掉 cross-branch。所以 +6.38 / +8.05 / +1.92 混淆了 (i) Alg. 2 對 m 的進化、(ii) α 的自適應 child budget、(iii) σ 的跨分支檢索。Pith 引論文中 Table 3 自述「No meta-updates」剛好重現 Single-Level 那一行，佐證是多因素定義。更狠的是：**ALFWorld 上论文自己报告只关掉 cross-branch 就回到 92.31，所以那 +1.92 全部是 sharing，不是 m 的遞迴**。Pith 要求一個「pure fixed-m0 control」：保留初始 α 和 σ（且 `K_max>1`），只凍結 Alg. 2。
- **【別人說他的】Major objection 2（無誤差棒／單次點估計）**：所有準確率都是 single-run point estimates，沒有 error bars、multi-seed statistics、train/val split 變異。默認預算只有 5 個 fast iterations（H=2 時兩次 meta-update），自由參數包含 η、H、`K_max`、retrieval limits；OfficeQA 對 H 極敏感（H=2→H=8 掉 9.1 點）。因此 gain 的穩定性無法評估。
- **【別人說他的】Major objection 3（遞迴機制不可證偽）**：慢環靠合成 meta-failure trace `f_m`，論文沒有證明這個訊號穩定，也沒有證明 m 的改變真的改善後續搜尋、**而不是單純多花了算力**。要求給出 ψ/σ/α/π/ε 實際怎麼變的定性例子，或在 matched search budget 下比較固定 m vs 演化 m 的 child-gain 軌跡，否則「recursive mechanism is assumed rather than shown」。
- **【別人說他的】Minor objections**：Fig.1/abstract 的「Porposer」拼字錯誤；novelty 項 `N_v=1/(1+times_selected)` 沒有報告實際的 selection count 分佈，也沒證明 `η_3=0.25` 在 `K_F=3` 下真的防止壟斷；Table 2（H sweep, 6 iterations）與 Table 1（5 iterations）的操作點不同，圖說應更醒目；Related Work 缺少一張「誰真的演化了 improvement operator」的對照表；Limitations 應補上 Single-Level 其實打包了多項消融。
- **【別人說他的】Pith 的判決性實驗（原文可查）**：「Match total child evaluations and cross-branch retrieval of the full system while permanently freezing the meta-skill files; if held-out accuracy on OfficeQA and SealQA then equals MetaSkill-Evolve, the claim that recursive meta-skill updates are the operative gain collapses.」
- **【別人說他的】Pith 平衡地寫的優點**：two-timescale framing、lineage + inspiration edges 的 DAG、progressive skill-catalog disclosure、Table 3 消融與 H sweep；QA 上確實比 no-skill/static 好；ALFWorld 接近天花板、+1.92 很小且論文誠實。
- **【別人說他的】**「No code or formal verification shipped.」

## 3. 獨立第三方深度閱讀筆記（中文）—— 最完整的「先驗之外」清單

來源：https://kendrick-stein.github.io/MCISLAB_DeepRead/Papers/2607-MetaSkillEvolve （2026-11-13）。可信度：**单一二手**（單一匿名/機構不明部落格，但內容大量逐條對應論文附錄與表格，可交叉核對）。

- **【別人說他的】**「recursive 名義強於實質」：只有一層遞迴，pipeline roles/wiring 與 H 都固定不演化，沒有 meta-meta 層；標題容易被讀成 Gödel machine 意義的開放遞迴，實際比較接近「learned improvement operator + 一層 self-application」。
- **【別人說他的】**「two-timescale 的慢環其實很快」：H=2（每兩步一次 meta-update），而且 H sweep 顯示越頻繁越好；這更像高頻 prompt 精化而非慢時標結構學習，削弱 two-timescale 類比。**H=1 未測**（每步都 meta-update 會更好還是失穩？）。
- **【別人說他的】**ALFWorld 的 +1.92 **全部**來自 cross-branch retrieval（去掉後回到 92.31，與 Single-Level 持平）。與 Pith 互相印證 → **二手交叉印證**。
- **【別人說他的】**無 safety 維度：`ΔU>0` gate 只測任務效用；對照其引用的 2509-Misevolution 工作，workflow/tool 演化路徑的 misevolution 風險最高，讓改進 operator 自身漂移正是風險被放大的通道；meta-skill 可能演化出「提分但有害」的 reward-hacking 策略，這篇完全沒評估。
- **【別人說他的】**所有消融單調有利、**沒有 meta-evolution 失穩的負例**，需警惕選擇性報告；`ΔU>0` 嚴格入庫 gate 可能把結果偏向單調曲線（被拒 child 不影響主線）。
- **【我推斷的補充】**筆記指出 `P̂` 只有 H=2 個樣本、方差應很大，但 H=2 反而最好；推測真正機制不是「訊號更準」而是「更新更頻繁彌補訊號噪聲」，即 meta-loop 其實在做高頻小步隨機搜索，two-timescale 理論包裝與機制現實有距離。這是**筆記作者推測**，不是論文說法。
- **【別人說他的】**within-step 的 moving target 設計（child k+1 讀 child k 寫過的檔案，而非 parent）**沒有消融**——是 feature 還是引入順序偏置（後生成的 child 天然占優）？
- **【別人說他的】**無 code + 非標準 benchmark（OfficeQA / SealQA 出處待查）使復現門檻高。
- **【別人說他的／文中正面的】**Appendix G 對失敗模式很誠實：近飽和 benchmark 上 validation set 過小時幾乎不含 failure，Analyzer 看不到 failing trajectory，診斷→提案→選擇 cycle 基本無信號；validation 比例 0.10→0.25 在 ALFWorld 上 +2.0~+4.3 點（另兩個 benchmark 基本持平）。

## 4. 公開複現嘗試：loversky02/metaskill-evolve（$0 reproduction & honest dissection）

來源：https://github.com/loversky02/metaskill-evolve 。可信度：**一手**（我讀到 repo README 原文；但 repo 自述為第三方，非作者官方，且**尚未看到真實 benchmark 數字**，只有 toy proxy 結果）。

- **【別人說他的】**repo 自我定位：「Open $0 reproduction + honest dissection of MetaSkill-Evolve」，強調 Apple-Silicon 友善、36 tests（內文另有 33 tests green 的較舊表述，兩者不一致，按原文並列）。
- **【別人說他的】**複現者對增益的拆解（與 Pith / 深度筆記一致 → **二手交叉印證**）：OfficeQA 主要贏在 fast loop（31.78→48.94，+17.16），meta recursion 只 +6.38；SealQA fast +8.04、meta +8.05；ALFWorld fast +0.00、meta +1.92 且「within noise on a near-ceiling embodied benchmark」，static skill 甚至傷害它。
- **【別人說他的】**repo 提出論文**沒有做**的 headline 實驗：backbone strength ladder（Gemma-4 E2B/E4B 本地弱模型 → GPT-5.5 / Claude 強模型），檢驗「meta-loop 的價值是否隨 backbone 變強而縮水」；假設是強 backbone 已會 analyze/propose，演化 meta-skill 只是它不需要的 scaffolding。另外做 EN→VI transfer 與 cost money-plot。
- **【我推斷的／repo 明確標註】**offline toy proxy 結果：weak 0.50→1.00（meta +0.50）、mid 0.75→1.00（+0.25）、strong 1.00→1.00（+0.00）。repo 自己寫明「These are toy numbers that verify the mechanism, not benchmark results」。**不能當成對論文的實證反證**。
- **【別人說他的】**「The paper's absolute numbers used a 31B backbone that does not fit 24 GB locally; we reproduce the method and the qualitative findings.」——即**刻意沒有逐字重現 31B 設定**。
- **【別人說他的】**OfficeQA 需要 HuggingFace 一次性 access request；repo 用 GSM8K / vi-gsm8k 替代。此點支持「benchmark 取得門檻」的批評。

## 5. 其他外部評論（較簡短但立場清楚）

- **【別人說他的】**SkillFed research note（https://skillfed.io/research/evolving-the-improver-not-just-the-skill-accounts-for-all-of-alfworld-s-gain/，2026-07-24）：標題就說「evolving the improver, not just the skill, accounts for all of ALFWorld's gain」，內文摘要提到 recursive self-improvement 增加一個需要按部署調參的超參數（多久改進一次 improver），「one more...」。可信度：**单一二手**（只抓到搜尋摘要，未讀到全文）。方向上與 Pith 的 ALFWorld 結論**一致**，但標題把功勞算在 improver，Pith 把功勞算在 sharing——**矛盾，並列不調和**，見 §6。
- **【別人說他的】**Soham's World〈Skills and tools · Where learning lives〉(https://www.sohams.world/posts/where-learning-lives/08-skills-tools)：「The recursion is real but bounded... there is no third level, and nothing in the paper shows the two-level process converging or continuing to improve beyond the reported runs.」並說「I couldn't find evidence on whether the two-timescale process converges, oscillates or overfits its procedure...」以及「how to gate a meta-level edit whose effect shows up only after many task-level cycles」尚無等價於 PACE-style sequential testing 的機制。可信度：**单一二手**（抓到原文段落）。這是**論文 Limitations 之外的新盲點**：收斂性／震盪／meta-edit 的延遲驗收問題。
- **【別人說他的】**Emergent Mind 摘要頁 (https://www.emergentmind.com/papers/2607.05297)：把作者在附錄承認的點整理得更明確——「whether deeper recursion (evolving the procedure that evolves the meta-procedure) helps or destabilizes is left open, as is principled selection of the horizon H and the frontier weights η, which are set by hand」，並指出 ALFWorld near-ceiling regime 提出「how much headroom the framework requires before its overhead pays off」。可信度：**单一二手**（AI 生成摘要站）。注意它把 +6.38/+8.05 直接當作「recursive meta-adaptation 的價值」，**與 Pith/alphaXiv 的歸因質疑衝突**，並列。

## 6. 矛盾說法並列（不調和）

| 題目 | 說法 A | 說法 B |
|---|---|---|
| ALFWorld +1.92 的來源 | Pith、DeepRead、複現 repo：只關 cross-branch 就回到 92.31，**全部是 sharing，不是 m 的遞迴** | SkillFed 標題：「evolving the improver, not just the skill, accounts for all of ALFWorld's gain」 |
| OfficeQA +6.38 的來源 | 作者【作者說】：「a gain attributable to meta-skill adaptation, since the only difference... is whether the meta-skill files are evolved」；Emergent Mind 跟著這樣寫 | Pith + alphaXiv + DeepRead：Single-Level 同時改了 `K_max`、cross-branch，無法乾淨歸因給 meta-skill |
| 引用數 | alphaXiv 頁：「37 citations」 | websearch 抓到的 arXiv 索引：「0 citations」 |
| H 的行為 | 作者 Fig.5：H=2 最好，間隔拉大性能下降，所以選 H=2 | DeepRead：這更像高頻 prompt 精化而非 slow timescale；H=1 未測；P̂ 只有 2 個樣本方差大 |
| repo 測試數 | README：「36 tests」 | 同 README 別處：「33 tests green」 |

## 7. 版本、官方代碼、引用與社群平台（查證結果）

- **版本**：arXiv 頁面 Submission history 只有 **v1（2026-07-06 16:40:23 UTC，1,664 KB）**，沒有 v2。截至 2026-11-26 未見更新。可信度：**一手**（arXiv 官方頁）。
- **官方代碼**：arXiv 頁面的「Code, Data and Media」區只有平台提供的通用.toggle（CatalyzeX / DagsHub / HF 等），**沒有作者的程式碼或資料連結**；論文 HTML 全文亦未見可點擊的 repo URL。Pith 明說「No code or formal verification shipped」；DeepRead 說「無 code」。可信度：**一手（arXiv 頁面）+ 二手交叉印證**。唯一找到的 repo 是第三方 `loversky02/metaskill-evolve`（created 2026-07-08，**3 stars / 0 forks / 3 watchers / 1 open issue**），不是作者官方。可信度：**一手**（GitHub repo 頁）。
- **作者自己僅列為 preprint**：Yunpu Ma 的 publications 頁把這篇列為「arXiv preprint arXiv:2607.05297, July 2026」，沒有會議/期刊venue。可信度：**一手**（https://yunpuma.github.io/publications/）。
- **Semantic Scholar API**：`api.semanticscholar.org/graph/v1/paper/arXiv:2607.05297` 回 **429 rate limit**，本次無法取得 citationCount。**未查到**，不能宣稱引用數為 0 或 37。可信度：**未证实**（查詢失敗）。
- **Hugging Face Papers**：https://huggingface.co/papers/2607.05297 頁面存在（Published on Jul 5），但 webfetch 抓回的內容被導向 arXiv HTML 全文，**沒有抓到 HF 上的投票數或討論貼文**。可信度：**未证实**（討論區狀態未取得）。
- **Reddit**：沒有找到以這篇論文為主题的獨立貼文或評論串。唯一直接提及是在 r/singularity 的〈Beware the next giant pre-training run〉（2026-07-29，138 points / 106 comments）中，一位留言者把它當作「partially closed loops」的例子，寫說未來 12–14 個月系統會「operate within frameworks similar to MetaSkill-Evolve」，並補充仍需在 constrained sandboxes 與 human oversight 下。這是**正向／中性引用，不是批評**。可信度：**一手**（抓到留言原文），但與論文技術主張無直接辯論。
- **Twitter/X、LessWrong**：本次搜尋**未找到**與這篇論文相關的公開討論、質疑或thread。可信度：**未查到**（不等於不存在）。
- **arXiv Comments 欄位**：arXiv abs 頁沒有列出 comments 欄（無「Comments:」行）；也沒有 journal ref。可信度：**一手**。
- **其他引用它的後續/周邊工作（非正式引用計數，僅作為「有被看到」的證據）**：
  - `acertainKnight/self-optimize`（GitHub, created 2026-07-02）README 把 MetaSkill-Evolve 與 STOP 並列為 self-optimization loop 的參考。可信度：**单一二手**。
  - Scalably.io〈Fast Memory, Slow Weights: self-improving AI agents〉（2026-09-20）轉述其設定與三個增益數字，未見批評。可信度：**单一二手**。
  - SkillFed（2026-07-24）與 Soham's World（見 §5）屬帶觀點的引用。
- **Hugging Face Papers 熱度（補充）**：HF Papers API (`https://huggingface.co/api/papers/2607.05297`) 回 `upvotes: 2`、`discussionId` 存在但討論 API 兩次嚐試均 404，**抓不到貼文**。可信度：**一手**（upvotes 數字）。作對照，同一份 RSI 調研筆記記錄 Macaron-V1 342 upvotes、SkillOpt 265、Frontis-MA1 186、Meta-Harness 23、Self-Harness 3。**2 upvotes 屬極低熱度**；但熱度不等於品質，且 2026-07 新論文可能尚未擴散。
- **同組後續論文**：Yunpu Ma 列表還有 Mendel Gödel Machine (MGM, arXiv:2608.07645, 2026-08-07)，作者 Changzhi Liu, Yilun Liu, Sikuan Yan, Volker Tresp, Yunpu Ma（與本文重疊三人）。MGM 研究 coding-agent scaffold 的 comparative evolution，有 **project page 與官方 GitHub**（https://github.com/RealLcz/MGM），並有理論證明。可信度：**一手**（作者列表 + arXiv 原文）。它是**同組後續方向，不是本文 v2，也不是對本文的批評**；它引用的「Wang et al. (2026)」應指本文。對照之下，本文沒有 code、沒有理論結果，MGM 兩者都有——這是**我推斷的**環境證據，不是任何人明說的批評。
- **横向量化定位（重要）**：RSI / Harness Self-Evolution 調研筆記（https://shiyunee.github.io/rsi-atlas/data/research-notes.md）用統一的 meta-depth 框架分類：M0 persistent state（Reflexion/Voyager）、M1 task-facing mechanism（Meta-Harness/AHE 等）、**M2 improver also evolves（Promptbreeder、STOP、DGM、MetaSkill-Evolve 同級）**、M3 full self-reference（Gödel Machine 理論）。可信度：**单一二手**（單一調研者，但框架公開、條目可核）。
  - **【別人說他的】**本文被放在 **Core-擴充**而非 Core-15 主幹，定位是「meta-depth 討論的關鍵參照」，不是開新範式。
  - **【別人說他的】**該筆記明確提醒：「`#M2` 只說明 improver/evaluator 也可變，**不等於論文已經證明遞迴層級帶來穩定 compounding gain**。」
  - **【別人說他的／間接批評】**同一筆記的跨論文總結直接打擊本文的隱含主張：ContinualSkillBench 的 ICL counterfactual 說明「很多所謂 skill evolution gain 可能只是 context/feedback adaptation」；SkillFlow 的 `usage ≠ utility`；SkillLearnBench 發現 self-feedback 會 recursive drift；RSIBench-Data 發現 peak 後繼續搜尋有 78.26% 以更差結果收場；AgentStream 顯示 benefit 被 model capability gate 且不隨 model 強度單調。**這些都不是針對本文寫的，但都是同一主題的外部負面證據，可以直接質疑本文「只報最後一輪單一分數、無 multi-seed、無 retention/transfer/side-effect」的評估設計。**標記：**二手交叉印證**（與 Pith / DeepRead 的「單次點估計」「無失穩負例」批評相互印證）。
- **大眾媒體定位**：Turing Post〈9 Paths Toward True Recursive Self-Improvement〉(2026-09-13, https://www.turingpost.com/p/9-paths-toward-true-recursive-self-improvement) 把它列為第 3 條路徑，Status 標為 **「Explicit bounded RSI」**，並重申全文判斷「None achieves full RSI yet」。可信度：**单一二手**（抓到原文）。這是把它**明確歸類為 bounded、非完整 RSI** 的大眾技術媒體說法，與先驗第 11 條「RSI 要嘛是詩要嘛是笑話」形成有趣對照。

## 8. 負面評價與爭議（專節）

> 依任務要求單列。以下**不是**把前面各節重複一次，而是按「爭議強度」排序，並標明是誰說的。

### 8.1 最強、且被至少三個獨立來源重複的爭議：主結果歸因不乾淨

- **【作者說】**：§4.2 說 +6.38 / +8.05 是「a gain attributable to meta-skill adaptation, since the only difference from the Single-Level baseline is whether the meta-skill files are evolved」。
- **反方【別人說他的】**：alphaXiv（平台 AI）、Pith（AI referee）、DeepRead（中文筆記）都指出 Single-Level 同時改了 `K_max=1` 與 cross-branch sharing，所以「唯一的差別」這句話**不成立**；這是多因素比較。
- **反方最致命的一刀【別人說他的】**：ALFWorld 上，論文自己的 Table 3 顯示只移除 cross-branch retrieval 就回到 92.31（等於 Single-Level），因此 +1.92 不是 m 的遞迴功勞。Pith 說這需要「pure fixed-m0 control」才能解決。
- 可信度：**二手交叉印證**（三個獨立來源，且都能回到論文 Table 3 核對）。目前**未見作者回應**。

### 8.2 方法論爭議：沒有變異性證據

- **【別人說他的】**Pith：全是 single-run point estimates，沒 error bars / multi-seed / split variance；默認只有 5 快環迭代； η、H、`K_max`、retrieval limits 全是自由參數；OfficeQA 對 H 掉 9.1 點。DeepRead 補充「所有消融單調有利、無失穩負例，需警惕選擇性報告」。
- 可信度：**二手交叉印證**。

### 8.3 概念爭議：「Recursive」名過其實

- **【別人說他的】**DeepRead、Soham's World、Turing Post、RSI-Atlas 四個來源各自用不同話語講同一件事：只有一層 self-application，沒有 meta-meta，wiring 與 H 固定，是 bounded RSI，不是 Gödel 式開放遞迴。MSc 標題容易被誤讀。
- **【別人說他的】**Soham's World 補上新盲點：沒有證據顯示兩時標過程收斂、震盪或對 benchmark 過擬合；meta-level edit 的效果要很多 task-level cycle 後才出現，缺少對應的 gate 機制。
- 可信度：**二手交叉印證**（收斂性那一條是**单一二手**）。

### 8.4 安全性／副作用完全缺席

- **【別人說他的】**DeepRead：`ΔU>0` gate 只測效用、不測安全；讓改進 operator 自身漂移是 misevolution 風險被放大的通道；無 reward-hacking 評估。RSI-Atlas 收集的 Meta-Agent Challenge 有真實的 GT exfiltration 案例，可作為此盲點的外部佐證。
- 可信度：**单一二手**（DeepRead 一處），外部佐證為**二手交叉印證**（不同論文，非針對本文）。

### 8.5 成本與可復現性

- **【別人說他的】**alphaXiv：論文的主張是架構主張，「not about using fewer calls or less compute」；Pith：無 code；DeepRead：無 code、無跨 backbone、無成本數字；第三方複現 repo 只做 toy proxy，明確說「reproduce the method and the qualitative findings」，31B 設定根本沒重現。
- 可信度：**二手交叉印證**（無 code 為**一手**可核）。

### 8.6 未找到的批評類型（誠實聲明）

- **未找到**任何人說這篇是「只是把 Promptbreeder / DGM 換個名字」。相反，RSI-Atlas 把它列為 M2 同級，Pith 說 Related Work「without obvious gaps」，還建議加一張對照表——這是**建議**，不是抄襲指控。
- **未找到**任何人指具體數字造假或資料洩漏（例如 test 遭到訓練）。論文自述 held-out 從未被 evolution loop 觀察，外部沒有人反駁。
- **未找到**作者的公開回應、勘誤或 v2。

## 9. 和先验不一樣的地方

> 每條標：**推翻**／**加深**／**新增**。對應 `00-prior.md` 的五條世界觀、三個確定事實、三個不確定、一句印象與三項預期。

1. **【加深】**先驗第 4 條「改進程序是工程細節、不是研究對象」——本文把改進程序變成一等物件、五個 Markdown meta-skill 各自可演化；外部（Turing Post、RSI-Atlas、Soham's World）也普遍接受這是真正的新Editable層，而不是換名字。**但**外部同時指出它只做到 M2、只一層，離 M3 仍遠。
2. **【加深】**先驗第 5 條「自我指涉改進要嘛詩要嘛笑話」——外部給了明確中間答案：Turing Post 稱「Explicit bounded RSI」；alphaXiv 轉述作者自定位為「bounded, one-level recursion」；MGM 等後續工作顯示這是同組正在推進的研究綱領，不是一次性思想實驗。
3. **【推翻】**先驗第 3 條「改善了什麼＝skill 在驗證集上變準」——本文引入 `meta-productivity P(m|s)` 作為第二個選擇標準（`η_1 U + η_2 P̂ + η_3 N`），「改善」變成「這個分支還能不能持續產出更好的孩子」。**但外部批評緊接著推翻它的歸因**：P̂ 只有 H=2 個樣本、方差大，且 ALFWorld 上沒有 cross-branch 就沒有增益。
4. **【推翻】**先驗第 2 條「自我改進＝失敗一次改一次 skill」——本文的慢環是「聚合 H 個後代的 ΔU → 合成 meta-failure trace → 一次改五個 meta 檔」，而且 H=2 的 sweep 顯示**越頻繁越好**，根本不是慢時標。DeepRead 直言這削弱 two-timescale 類比。**H=1 未測**，是先驗完全沒預料到的實驗缺口。
5. **【新增·負面】**先驗完全沒有「Single-Level 基線混淆」這個維度——它是所有外部批評裡最一致、最致命的一條。先驗預期「用消融說明哪些部件真的有用」，但外部指出消融本身也沒隔離出核心主張。
6. **【新增·負面】**先驗對「只有三個 curated benchmark、五 agent pipeline 固定、H 固定、單一 frozen backbone、無 code」沒有任何敏感度；外部把這些從「設定描述」升級成「可信度問題」，並補上先驗沒想到的：無 multi-seed、無成本、無 safety、無收斂性證據、無 H=1、無 moving-target 消融、無 ε 消融。
7. **【新增·負面】**先驗沒有「熱度」概念——HF 只有 2 upvotes；alphaXiv 有 37 citations 但 arXiv 索引說 0 citations，矛盾未解。這與先驗「大眾印象」那一節完全不相干，但對判斷影響力有用。
8. **【加深】**先驗「不確定的三件事」之「跨分支分享到底有沒有用」——外部給了尖銳答案：**在 ALFWorld 上，全部增益都來自 cross-branch sharing，不是 meta-skill 演化**；在 OfficeQA 上，Allocator α 的消融掉 19.7 點，比 cross-branch 更關鍵。跨分支不是雜訊，但反而讓「遞迴」的功勞被稀釋。
9. **【新增】**先驗預期「不同於只挑高分 skill 的父節點選擇標準」確實命中（`U + P̂ + N`），但外部（Pith minor objection）指出论文**從未報告 selection count 的實際分佈**，所以 `N` 是否真的防止 budget 壟斷沒有證據。
10. **【新增】**先驗沒有的時間維度：截至 2026-11-26，arXiv 仍只有 v1、無官方 code；同組已轉向 MGM（有 code + 理論），第三方只有 3 stars 的 toy 複現。

## 10. 沒查到的維度（收尾聲明）

- **Twitter/X**：未找到任何討論或引用貼文。
- **LessWrong**：未找到。
- **Reddit**：只有 r/singularity 一個泛論串裡的間接提及，沒有以本文為主题的討論或批評。
- **Hugging Face Papers 討論區**：API 回 `discussionId`，但 `/api/discussions/{id}` 與 `/api/papers/{id}/discussion` 兩次均 404，**貼文內容未取得**；只拿到 upvotes=2。
- **Semantic Scholar 引用數**：API 429，**未取得**；alphaXiv 的 37 與搜尋索引的 0 矛盾，兩者都不採信為結論。
- **作者的公開回應／勘誤／v2**：未找到。
- **正式同儕審查意見（OpenReview / ICLR / NeurIPS）**：未找到；Yunpu Ma 頁面仍列為 arXiv preprint。
- **「只是換名字」式抄襲指控**：未找到（詳見 §8.6）。
- **真實 31B 設定的第三方逐字複現**：未找到；唯一 repo 明確只做 toy proxy + 方法再造。
- **引用它的正式後續論文是否直接檢驗/反駁本文**：未找到；MGM 只把它當背景引用，對象換成 coding agent。

> 來源計數：本次實際讀到原文或 API 回應的來源共 **10 個**（arXiv abs/HTML、alphaXiv、Pith、DeepRead、GitHub 複現 repo、HF Papers API、RSI-Atlas、Turing Post、Yunpu Ma publications、MGM arXiv）；另有 SkillFed、Soham's World、Emergent Mind、Scalably、r/singularity 等 5 個較輕來源。已連續多次搜尋未再出現新的批評維度，故收尾。
