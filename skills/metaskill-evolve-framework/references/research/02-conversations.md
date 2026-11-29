# 02 · 作者公開對話／演講／幻燈片／部落格／GitHub 與技術背景材料

> 調研截止日：2026-11-26。目標論文：arXiv:2607.05297《MetaSkill-Evolve: Recursive Self-Improvement of LLM Agents via Two-Timescale Meta-Skill Evolution》(2026-07-06, Zefeng Wang, Minxi Yan, Jinhe Bi, Sikuan Yan, Volker Tresp, Yunpu Ma；LMU Munich / CUHK / MCML / MemAgents Lab)。
> 先讀過 `00-prior.md`；本檔刻意找與先驗**不同**的東西。
>
> 可信度標記：
> - **一手**：論文原文、官方倉庫／專案頁、平台上當事人自己發的原文（我讀到原始載體）。
> - **二手交叉印證**：兩個以上獨立來源講同一件事，但我沒讀到原始載體。
> - **單一二手**：只有一個間接來源轉述。
> - **未證實**：推測、無法追溯到原文。
>
> 歸屬標記：**【作者說】**／**【別人說他的】**／**【我推斷的】**。
>
> 邊查邊寫，本檔會隨搜尋進度更新。

## 調研狀態

已完成（2026-11-26）：先驗已讀；共 16 條條目，涵蓋論文原文、MCML 機構頁、作者個人頁（演講／出版物）、第三方重現倉庫、Skill∞ 外部批評、MGM 同組後續、SkillNEO 外部對照，以及 Promptbreeder／DGM／GEPA／EvoSkill／SkillWeaver／SkillsBench 六篇前作；文末附上「和先驗不一樣的地方」14 條與「沒查到的維度」。**未找到作者官方程式碼倉庫**。

## 一、作者本人／機構的一手材料

### 條目 1 · 論文原文（arXiv:2607.05297v1，2026-07-06）
- 來源：https://arxiv.org/abs/2607.05297 ; 全文 https://arxiv.org/html/2607.05297v1
- 日期：2026-07-06（v1，提交者 Zefeng Wang）
- 可信度：**一手**
- 歸屬：**【作者說】**
- 與任務直接相關的原文證據：
  - 兩時間尺度的**動機**不是「模仿生物／認知」，而是車間裡的兩個失效模式：慢循環太頻繁會讓 meta-skill 吃到「single-example noise」；太稀有會讓 meta-skill 相對 drifting task skill 過期，重寫打到 fast loop 已經走過的編輯上、覆蓋有生產力的改動（§3.5、§4.4）。
  - H 實驗的設計是「固定 meta-update 次數為 3，讓 fast iterations = 3H， sweep H∈{2,4,8}」——即**固定 meta 更新次數而非固定總迭代數**，所以 H=2 那格是 6 次迭代／3 次 meta 更新，與主表預設的 5 次迭代／2 次 meta 更新是不同操作點，作者自己明說兩者數值不應逐格相等（§4.4）。這是先看驗不太會預期的細節。
  - η=(1.0, 0.5, 0.25)、H=2、5 次 fast iteration、Kmax=3／初始 K=2、frontier K_F=3、p_cross=0.2、L_same=3、L_cross=2（先 3× over-fetch 再 LLM rerank）全在 Appendix D「Defaults」；沒有給出調參詳情或 sensitivity 表（只有 cross-branch candidate limit 的口述結論：適度分享有好處，過度會帶進結構不同分支的無關 inspiration 雜訊）。
  - 五 agent 分工的由來：作者說既有的 analyze→propose→evolve 環節**少了兩個 typed stages**，所以加了 Retriever（σ，跨分支分享）與 Allocator（α，自適應 child budget），合起來才是 Analyzer/Retriever/Allocator/Proposer/Evolver（§1 contribution 2）。
  - **【我推斷的】** η 的 1 : 0.5 : 0.25 幾何遞減沒有在文中被推導或消融；作者只定性說三項各自對應 greedy search 的一種失效（η2=0 鎖死在高 U 停滯點、η3=0 塌到單一 lineage、η1=0 相信單 child 雜訊）。換句話說「為什麼是 0.5 和 0.25」在公開材料裡**未找到**解釋。

### 條目 2 · MCML 官方 publication 頁（機構背書，非作者訪談）
- 來源：https://mcml.ai/publications/wyb+26/
- 日期：頁標「Preprint, Jul. 2026」（抓取日 2026-11-26）
- 可信度：**一手**（機構官方頁面，摘要逐字等同 arXiv）
- 歸屬：**【作者說】**（僅摘要，由機構轉載）
- 內容：列出六位作者、MCML group（Tresp group；Yunpu Ma 同時在 Schütze group）、研究領域 A3 Computational Models、BibTeX key `WYB+26`、標為 **Spotlight**；**Links 只有 arXiv 一項，沒有 code / project page / video / poster / slides**。個人頁連結指向 `tresp-lab.github.io/people/`、`yansikuan.github.io`、`yunpuma.github.io`、LinkedIn。
- **【我推斷的】** 機構頁把這篇標 Spotlight，但沒有任何演講或程式連結；這與「論文寫完即公開、缺乏對外溝通材料」的印象一致，但不能當作作者不重視的證據。

### 條目 3 · 作者官方程式碼：未找到
- 來源：arXiv abs 頁「Code, Data and Media Associated with this Article」區塊（https://arxiv.org/abs/2607.05297 ，抓取日 2026-11-26）；MCML 頁（條目 2）；GitHub 搜尋 `MetaSkill-Evolve` / 六位作者名
- 日期：2026-11-26
- 可信度：**一手**（我直接讀了頁面上的連結區）；**未找到一手倉庫**
- 歸屬：**【我推斷的】**
- arXiv 頁的 CatalyzeX / DagsHub / Hugging Face / Replicate 等摺疊區都是通用入口，**沒有任何已掛上的具體 repo 或 space**。六位作者名下也沒有檢索到官方 `metaskill-evolve` 倉庫（珍貴的是反而找到第三方重現，見條目 4）。

### 條目 4 · 第三方重現倉庫（**不是作者的**）
- 來源：https://github.com/loversky02/metaskill-evolve
- 日期：抓取日 2026-11-26（repo 22 commits；3 stars / 0 forks）
- 可信度：**一手**（我讀到原始 README）；歸屬：**【別人說他的】**（第三方對論文的拆解）
- README 自述「Open $0 reproduction & honest dissection」，用 mock/proxy backbone 完成 M1–M5（engine、五 agent + fast loop、slow loop、benchmark adapters、四個 experiment harness），33 tests green；Apple-Silicon / MLX、Gemma-4 E2B/E4B 當弱 backbone。
- **別人提出的、論文沒有的假設**：隨 backbone 變強，meta-loop 的邊際價值遞減（strong backbone 已經「會 analyze/propose」，evolved meta-skill 只是它不需要的 scaffolding），因此 recursive self-improvement 主要對便宜／弱模型值得。offline toy 數字 weak +0.50 / mid +0.25 / strong +0.00。作者自註「these are toy numbers that verify the mechanism, not benchmark results」。另有 EN→VI transfer 與 cost-vs-gain money plot 兩個論文沒做的角度。
- **【我推斷的】** 第三方把論文表 1 拆成「快循環拿了大頭、慢循環是 modest, task-dependent bonus」；論文本身也報 +17.16 vs +6.38（OfficeQA），但作者的修辭是「each design choice pays off independently」。第三方的「honest angle」是外部解讀，不應算作者觀點。

### 條目 5 · Yunpu Ma 本人主頁的公開演講紀錄（**找到演講，但沒找到幻燈片**）
- 來源：https://yunpuma.github.io/ 與 https://yunpuma.github.io/news/ （抓取日 2026-11-26）
- 日期：條目本身標 2026-11 / 2026-09 / 2026-07 等；頁面 last update 未標，但列出至 Nov 2026
- 可信度：**一手**（作者本人維護的個人頁，我讀到原始貼文文字與照片）
- 歸屬：**【作者說】**（news 是自述）
- 最相關的一條：**Nov 2026 — “Recursive Self-Improvement: From Evolving Agents to Evolving Ecosystems” at Huawei Snow Mountain Summit 2026，2026-11-05～06，法國 Chamonix 的 Les Aiglons**。主頁放了三張照片（講者特寫、題為 recursive self-improvement 的投影片全景、團體照），但**照片檔案本身沒有可下載的 slides PDF，也沒有文字稿／錄影連結**。
- 其他相關：
  - Sep 2026 主辦 NICE Seminar #198，由 Yilun Liu、Changzhi Liu 講 **Mendel Gödel Machine: Recursive Self-Improving Coding Agents via Comparative Evolution**（https://reallcz.github.io/MGM/ ）；這篇作者含 Sikuan Yan、Volker Tresp、Yunpu Ma，是同組的後續 RSI 工作。
  - Jul 2026 受邀講 “Memory in Agentic AI”（Global Software Technology Summit 2026, AI Native Software, European Session, Berlin）；Jun 2026 “Agentic Memory”（Apple Workshop on Reasoning and Planning 2026）；May 2026 Huawei STW 2026 受邀演講（未給題目）。
  - 研究興趣欄直接列 **Recursive Self-Improvement**；about 欄自述目標是「foundation models and agentic systems that continually learn, collaborate, and adapt」，並說目前 focus 在「LLM-based multi-agent systems that communicate, coordinate, and **improve through reflection and experience**」。
- **【我推斷的】** 這是最接近「作者公開演講談到 RSI」的一手材料，題名從「Evolving Agents」推到「Evolving Ecosystems」，與 MetaSkill-Evolve 的 branch-local / per-lineage meta-skill 方向一致；但**沒有講稿，不能宣稱他在演講中講了 MetaSkill-Evolve 的 H／η／五 agent 選擇**。

### 條目 6 · Sikuan Yan 個人頁的 talks & service
- 來源：https://yansikuan.github.io/service/ 、https://yansikuan.github.io/ （頁面標 last updated 2026-11-12）
- 日期：Sep 10, 2026 / 2025
- 可信度：**一手**（本人維護頁面）；歸屬：**【作者說】**
- 演講：2026-09-10 在 JPMorgan Chase Global AI team 講 “From Long-horizon memory agent to multimodal memory agent”；2025 NICE 講 “Reinforcement Learning for Memory Agent”（有影片 https://www.youtube.com/watch?v=V3A0gY2ALEY ）；2025 Munich Re 講 “Memory Agent for Industry”。
- **【我推斷的】** 他的公開演講主題集中在 memory / agentic RL，**沒有找到談 MetaSkill-Evolve 或 skill evolution 的演講**；同頁 publications 也沒列 MetaSkill-Evolve（只列 Memory-R2、PyraVid、EchoRL、Memory-R1、Self-Evolving Multi-Agent Systems 等），可能只是「selected publications」的取捨，不代表他不參與。

### 條目 7 · 外部（**非同作者**）對 MetaSkill-Evolve 的公開批評：Skill∞（arXiv:2610.35434v1，2026-10-26）
- 來源：https://arxiv.org/html/2610.35434 ；作者 Wangcheng Tao、Zhanglu Yan、Han Wu、Weng-Fai Wong（NUS / CityU），**與 MetaSkill-Evolve 六位作者無重疊**
- 日期：2026-10-26
- 可信度：**一手**（我讀到批評者的原文）；歸屬：**【別人說他的】**
- 原文兩處直接點名：
  - Abstract：「Even methods that evolve a meta-skill **confine it to a fixed pipeline and relearn it for each task**.」
  - §1 / §2：MetaSkill-Evolve「each search branch carries a meta-skill that configures the five agents of its pipeline, and the same pipeline refines this meta-skill. **However, the pipeline’s roles and wiring remain fixed, and each meta-skill is bound to the task skill it evolves with.**」
- 這正好擊中先驗第 4 條「改進程序本身是工程細節」的反面：MetaSkill-Evolve 把改進程序變成物件，但**自己仍把五 agent 的角色與接線當作不可改的工程細節**，且 meta-skill 是 lineage-local、每個 task 重學，不像 Skill∞ 那樣跨任務 reuse。Skill∞ 稱自己的 ∞ 是「兩個迴路在 meta-skill 交會」，並把 reviewer、budget、selection 全放進可改的 meta-skill；且明言 **scoring 不可被 self-improvement 改動**，以免 reward tampering。
- Skill∞ 給了成本數字：self-improvement 約等於 11 次 task skill 優化，攤到 83 個 task 上 <15% 額外成本；meta-skill 自改讓 SkillsBench pass rate 55.9→60.7。它釋出程式承諾在 https://github.com/taowangcheng/Skill-Infinity （「will be released」，抓取時未核實內容）。
- **【我推斷的】** Skill∞ 是極好的「和先驗不一樣」對照：它把 MetaSkill-Evolve 的 bounded one-level recursion 重新定位成「只改了 agent 的 prompt 檔，沒改 agent 的組織」，並提出跨任務分攤成本的解法。這是外部學者對本文侷限的直接表述，比本文自己的 Limitations（「five-agent pipeline is itself fixed… meta-updates fire at a fixed horizon H」）更具體。

### 條目 8 · 同組後續工作 Mendel Gödel Machine（arXiv:2608.07645，2026-08）
- 來源：https://arxiv.org/pdf/2608.07645 ；項目頁 https://reallcz.github.io/MGM/ ；https://yunpuma.github.io/publications/
- 日期：2026-08（Yunpu Ma 主頁列為 Aug 2026 精選第一篇）；NICE Seminar #198 在 2026-09 講過
- 可信度：**一手**（作者主頁與論文）；歸屬：**【作者說】**
- 作者 Changzhi Liu、Yilun Liu、Sikuan Yan、Volker Tresp、Yunpu Ma。摘要自述：既有 self-improving coding agents「derive self-modification from a **single failure trajectory at a time**, overlooking rich comparative signals available in the agent’s expanding archive of past attempts」；為此加入 reaction-norm mutation（同時用多任務軌跡改 agent）與 **cross-lineage hybridization（用另一 lineage 的 reference agent 在同一任務上的軌跡來改 agent）**，並在 additive fitness landscape 模型下證明收斂更快更好。
- **【我推斷的】** 這與 MetaSkill-Evolve 的 σ（跨分支 inspiration）和 P(m|s)（用後代增益衡量改進策略）是同一個研究群在 1 個月內從「skill 檔」換到「agent 原始碼」的平行探索：共同主題是**單一失敗軌跡不足以驅動自改，要用跨 lineage／比較性訊號**。文中MetaSkill-Evolve 自己只說 cross-branch retrieval「適度有益、過度 noisy」，MGM 則把 cross-lineage 變成正式的突變算子並給出證明。這是先驗第 2 條（失敗一次改一次）的明確反例。

### 條目 9 · 作者主頁上 MetaSkill-Evolve 的呈現方式
- 來源：https://yunpuma.github.io/publications/ （抓取日 2026-11-26）
- 可信度：**一手**；歸屬：**【作者說】**（僅摘要轉載）
- 在 2026 清單中列為第 18 項，標「arXiv preprint, July 2026」，附 Abs/Bib/PDF 三個按鈕；**沒有 Code / Project page / Slides / Video 按鈕**；同頁其他論文（如 Memory-R2、PyraVid）則明確有 GitHub Code 連結。
- **【我推斷的】** 同頁有 code 按鈕的論文都有倉庫，MetaSkill-Evolve 沒有，支持條目 3 的結論：作者沒有公開官方實作。

## 二、前作／對照工作的一手材料：它們如何處理「改進規則本身固定」

### 條目 10 · Promptbreeder（arXiv:2309.16797v1，2023-09-28）
- 來源：https://arxiv.org/abs/2309.16797 ；全文 https://arxiv.org/html/2309.16797v1
- 可信度：**一手**；歸屬：**【作者說】**（Fernando 等，Google DeepMind）
- 對「固定改進規則」的回答：**部分解決，但只到二階**。§3 明說 P′=LLM(M+P)，M′=LLM(H+M)：task-prompt 由 mutation-prompt 突變，mutation-prompt 又由 **hyper-mutation prompt H** 突變；§3.2.3 把這叫「evolution of evolvability」，直接對應 MetaSkill-Evolve 想要的 recursive。可是 H 本身是寫死的字串（"Please summarize and improve the following instruction:"），九個 mutation operator 也是固定的，且 **crossover 明確不套用在 mutation-prompts 上**（§3.2.5）。換句話說 Promptbreeder 讓改進規則可演化，但「改寫改進規則的規則」仍固定。
- 另有一個與 MetaSkill-Evolve 相似的設計動機：APE 三輪後報酬停滯（diminishing returns），Promptbreeder 用 diversity-maintaining evolutionary algorithm 對抗；用 lineage elite 歷史、population  Embedding 去冗余（cos>0.95 剔除）、甚至「故意把 ascending 排序說成 descending」來騙 LLM 增加多樣性。MetaSkill-Evolve 的 N(b) visitation cooling 與 3× over-fetch + LLM rerank 是同一家族的「 Anti-stagnation 工程」，只是被放進 meta 物件裡。
- **【我推斷的】** 先驗第 5 條說 Promptbreeder「稍微落地但和 agent skill 檔是兩個世界」——這句需要修正：Promptbreeder 的超突變是**真正把改進規則當演化物件**，MetaSkill-Evolve 的核心主張在概念上是它的 skill-file 版本，差別在於 substrate（prompt vs SKILL.md）、粒度（單一 mutation-prompt vs 五個職能檔）、以及是否 branch-local。

### 條目 11 · Darwin Gödel Machine（arXiv:2505.22954，v1 2025-05-29 / v3 2026-03-12）
- 來源：https://arxiv.org/abs/2505.22954 ；代碼 https://github.com/jennyzzt/dgm
- 可信度：**一手**；歸屬：**【作者說】**（Zhang、Hu、Lu、Lange、Clune）
- 對「固定改進規則」的回答：**直接改自己的原始碼，因此 operator 與 artifact 一體**。「iteratively modifies its own code (thereby also improving its ability to modify its own codebase)」，同時維護 growing archive、取樣 agent 生「新且有趣」版本，形成 open-ended tree。它把 Gödel 的「證明改進有益」換成**在 coding benchmark 上實證驗證**，並明說 meta-learning 受限於 first-order improvements 與人類設計的 search space。
- **【我推斷的】** MetaSkill-Evolve  paper 的 related work 把 DGM 歸為「recurse on code under one global policy」，自己則是「recurse on skill files + branch-local policy + bounded one-level」。先驗把 DGM 當「思想實驗」不太準確：它已有程式、有 SWE-bench 20→50% 的實證數字。真正的差距是**改動對象與安全邊界**（可執行程式 vs Markdown skill 檔），不是「有沒有落地」。

### 條目 12 · GEPA（arXiv:2507.19457，v1 2025-07-25 / v2 2026-02-14，ICLR 2026 Oral）
- 來源：https://arxiv.org/abs/2507.19457 ；代碼 https://github.com/gepa-ai/gepa
- 可信度：**一手**；歸屬：**【作者說】**（Agrawal 等）
- 對「固定改進規則」的回答：**沒有把改進規則本身當物件**。GEPA 是 prompt optimizer：取樣軌跡 → 用自然語言反思診斷 → 提議並測試 prompt 更新 → **從自己嘗試的 Pareto frontier 組合互補教訓**。亮點是少量 rollout 換大增益（比 GRPO 平均 +6%，最多 +20%，rollout 少至 1/35）與「Pareto frontier 不只是挑最高分」。
- **【我推斷的】** MetaSkill-Evolve 的 P(m|s) + U + N frontier score 可被讀成 GEPA「Pareto 不是 top-1」思路的結構化版本：GEPA 保留互補教訓，MetaSkill-Evolve 保留「還在產生有用後代」的 lineage；但 GEPA 的反思／合併規則本身仍是人寫的，正符合本文批評的「how it improves is authored once and held fixed」。

### 條目 13 · EvoSkill（arXiv:2603.02766，2026-03-03）
- 來源：https://arxiv.org/abs/2603.02766
- 可信度：**一手**；歸屬：**【作者說】**（Alzubi 等）
- 對「固定改進規則」的回答：**典型的單層自我改進**。analyze execution failures → propose 新 skill／編輯既有 skill → materialize 成 structured skill folders；用 **agent programs 的 Pareto frontier** 選擇，只保留在 held-out validation 進步的 skill，底層模型凍結。OfficeQA +7.3%、SealQA +12.1%，SealQA evolved skill 零樣本遷移到 BrowseComp +5.3%。
- **【我推斷的】** 有趣的是 EvoSkill 做的是 **skill 層級的 transfer**（skill 從一任務搬到另一任務），而 MetaSkill-Evolve 做的是 **改進策略的 transfer 受阻**（meta-skill 是 branch-local，只能靠 σ 的 meta-level retrieval 漂移）。也就是說 MetaSkill-Evolve 用 H=2 細節換來 lineage 適應性，卻放棄了 EvoSkill 那種直接跨任務復用的簡單路徑——這正是 Skill∞ 後來批評的點。

### 條目 14 · SkillWeaver（arXiv:2504.07079，2025-04-09）
- 來源：https://arxiv.org/abs/2504.07079
- 可信度：**一手**；歸屬：**【作者說】**（Zheng 等）
- 對「固定改進規則」的回答：**不解決，且問題不同**。SkillWeaver 讓 web agent 在網站上自主發現 skill、練習、把練習經驗蒸餾成可插拔 API，重複探索擴充 skill library；WebArena / 真實網站相對成功率 +31.8% / +39.8%，強 agent 合成 API 可讓弱 agent +54.3%。它關心的是 **skill 的發現、精鍊、組合與跨 agent 共享**，不是「改進流程本身是否可改」。
- **【我推斷的】** 先驗第 1 條「skill 就是一份可編輯 Markdown 程序」對 SkillWeaver 要打折：它產出的是 **API**（可執行封裝），MetaSkill-Evolve 才把 skill 明定為 Markdown 檔；兩者對「skill」的定義已不同。

### 條目 15 · SkillsBench（arXiv:2602.12670，v1 2026-02-13 / v4 2026-06-14）
- 來源：https://arxiv.org/abs/2602.12670
- 可信度：**一手**；歸屬：**【作者說】**（Li 等，大陣容）
- 對「固定改進規則」的回答：**它不碰這問題，只負責量「skill 到底有沒有用」**。87 tasks / 8 domains，paired no-Skills vs curated-Skills 評估 18 model-harness 設定：平均 pass rate 33.9%→50.5%（+16.6pp），配置級增益 +4.1～+25.7pp；**最多三個 module 的 focused skill 勝過大而全的 bundle**；小模型配 skill 可打贏沒 skill 的大模型。
- **【我推斷的】** 這條「focused ≤3 modules 較好」與 MetaSkill-Evolve「五個 meta 檔一次全改」方向相反；MetaSkill-Evolve 的 whole-mm rewrite 是為了跨元件一致性（π 假設更細的 tag vocabulary 就要跟 ψ 一起改），不是為了精簡。先驗第 3 條「改善 = 驗證集變準」在 SkillsBench 脈絡下被強化：它證明 paired evaluation 本身就是研究對象，而不只是 evolution 的計分器。

### 條目 16 · SkillNEO（arXiv:2610.20926，v1 2026-10-14 / v2 2026-10-20）：**外部對照，不是同作者群**
- 來源：https://arxiv.org/abs/2610.20926 ；全文 https://arxiv.org/html/2610.20926v2
- 可信度：**一手**；歸屬：**【別人說他的】**（Enze Ma、Chunyu Miao、…、Philip S. Yu、Zhen Wang，**與 MetaSkill-Evolve 六位作者零重疊**）
- **先釐清**：它常被誤以為是同組後續（我起初也這樣假設），但作者名單完全不同，**不能當作作者自我修正／加深**。只能當外部對照。
- 對「 elitist 篩選」的直接反例：摘要明說「improvement may require several interdependent edits, so low-reward versions can still be worth developing」；要求立刻拿 reward 會在好處浮現前丟掉有用的部分修補。SkillNEO 把「**要拿來用的版本**」與「**要繼續改的版本**」分開選，用相關版本在同一任務上的表現比較，找出該保留的步驟與剩下的失敗，並可用後來證據回頭修早期版本（non-elitist）。
- 數字：86 個 SkillsBench tasks／8 domains，GPT-5.4 Mini 平均 reward 49.1%→66.4%；同一批改過的 skill 在 41 個 task 上讓 Luna +10.5pp、GPT-5.5 比其 published original-skill 高 10.6pp；search history 中確實出現低分版本最終長成被選用的 skill。
- **【我推斷的】** 這與 MetaSkill-Evolve 的 frontier score（U 加 ΔU 加 P）形成有意思的張力：MetaSkill-Evolve 的 ΔU≤0 孩子**不進 archive**（但留在 DAG 供 σ 取 inspiration），SkillNEO 則主張低分版本應被**主動繼續編輯**。兩者都反對純 greedy top-1，但一個用 quality-diversity 保存 lineage 多樣性，一個用 non-elitism 保存「尚未兌現的部分修補」。這是先驗第 3 條「改善＝驗證集變準」的另一種反例。

## 三、和先验不一样的地方

> 每條標 **推翻 / 加深 / 新增**。只列與 `00-prior.md` 不同的；與先驗一致的不重複。

1. **【加深】** 先驗說「改進程序是工程細節，不是研究對象」。MetaSkill-Evolve 確實把它變成物件，但**它自己的五 agent 角色與接線仍是固定的**（論文 Limitations + Skill∞ 點名）。所以更準確的說法是「改進程序的**內容**被學了，改進程序的**組織**沒有」；不是一次到位，而是往回退了一格。（條目 1、7）

2. **【推翻】** 先驗把 Promptbreeder 當成「稍微落地但和 agent skill 檔是兩個世界」。Promptbreeder 已有真正的 hypermutation（M′=LLM(H+M)），是自指自我改進的實作，不是詩；MetaSkill-Evolve 是它的 skill-file / 五職能 / branch-local 版本。兩者差在 substrate 和粒度，不在「有沒有做」。（條目 10）

3. **【推翻】** 先驗把 DGM 當思想實驗一脈。DGM 有程式（jennyzzt/dgm）、有 archive / open-ended tree、有 SWE-bench 20→50% 與 Polyglot 14.2→30.7% 數字，且明確說自己「改自己的程式碼時也提升了改程式碼的能力」。它是 MetaSkill-Evolve 在 related work 裡認真區分的對照，不是背景神話。（條目 11）

4. **【新增】** 兩時間尺度與 H=2 的**真實動機是訊號雜訊 vs 過期**，不是認知時標或仿生。H 敏感性實驗固定 meta-update 次數＝3、讓 fast iterations=3H，所以 H=2 格（6 iter／3 update）和主表預設（5 iter／2 update）是不同操作點；作者自己提醒不能逐格對上。η=(1.0,0.5,0.25) 只給了「各項防止一種 greedy 失效」的定性理由，**沒有解釋為什麼是 0.5 / 0.25**。（條目 1）

5. **【新增】** 五 agent 分工的由來是先「既有 analyze→propose→evolve 少了兩類 typed stage」，才補上 Retriever（σ）與 Allocator（α）；不是先有五個 agent 再分配工作。消融顯示哪個元件最重要**隨 domain 翻轉**：OfficeQA 是 α（−19.7pt）最大，SealQA 是 π 最大，ALFWorld 又是 π 最大且 **cross-branch retrieval 單獨貢獻了全部 +1.92**。（條目 1）

6. **【加深】** 先驗懷疑「跨分支分享到底有沒有用」。一手答案是「適度有用、過度有害」，而且有質的差異：ALFWorld 上拿掉 cross-branch 就精確回到 single-level 水準；OfficeQA 拿掉則 55.32→39.84。作者的機制說法是分支提供了 structurally different failures 的無關 inspiration。（條目 1）

7. **【加深】** 先驗懷疑「每次失敗改一次會被單一案例噪聲帶偏」。作者給的兩層解法：fast loop 用 worst-case 但**用 validation ΔU 判定**而非信任單例；slow loop 每 H 次聚合最近 H 個後代的 ΔU 成「meta-failure trace」，讓同一個 Analyzer prompt 服務兩個時間尺度。另加上 ΔU≤0 的孩子不進 archive 但**仍留在 DAG 裡當 σ 的 inspiration**——失敗試驗沒有被丟掉。（條目 1）

8. **【新增】** MetaSkill-Evolve 的 frontier score 三項裡，P(m|s) 被作者明確 called 成 **quality-diversity descriptor**，目的是保存 improvement-policy 的多樣性，不只是挑高分。這和 GEPA 的 Pareto frontier、Promptbreeder 的 diversity operators 是同一條脈絡。（條目 1、10、12）

9. **【新增】** 找到作者公開演講：**Yunpu Ma, 2026-11-05～06 Huawei Snow Mountain Summit（Chamonix）“Recursive Self-Improvement: From Evolving Agents to Evolving Ecosystems”**，個人頁有照片但沒有講稿／投影片 PDF／錄影。另有 2026-09 NICE Seminar #198 由同組講 Mendel Gödel Machine。（條目 5、8）

10. **【新增／反向證據】** **未找到作者官方程式碼倉庫**：arXiv、MCML、Yunpu Ma 個人頁都只有 PDF／Abs／Bib；GitHub 上唯一名為 metaskill-evolve 的 repo 是第三方 `loversky02` 的 $0 reproduction。作者個人頁上其他論文有 Code 按鈕，這篇沒有。（條目 3、4、9）

11. **【新增】** 同組（Sikuan Yan / Volker Tresp / Yunpu Ma）一個月後的 Mendel Gödel Machine 把 cross-lineage hybridization 變成正式突變算子並給收斂證明，直接回應 MetaSkill-Evolve 只敢「σ 取 inspiration」的保守做法；可視為作者陣營自己對「單一失敗軌跡不足」的補充。（條目 8）

12. **【新增】** 外部 Skill∞（NUS/CityU，非同作者）把 MetaSkill-Evolve 定位成「把 meta-skill 綁在 task skill 上、且侷限在固定 pipeline 裡，每個 task 都要重學」，並提出跨任務 meta-skill reuse + 把 reviewer/budget/selection 也寫進可改的 procedure，同時明定 **scoring 不可被 self-improvement 改動**以避免 reward tampering。這是「改進規則可改」的下一步，也是對本文 boundary 的具體批評。（條目 7）

13. **【加深】** SkillsBench 的 paired evaluation 顯示 focused skill（≤3 modules）優於 large bundle；MetaSkill-Evolve 的 whole-mm 五檔同時改是為了一致性而非精簡，兩者張力值得留意。（條目 15）

14. **【新增】** 外部 SkillNEO（`2610.20926`，作者與本文零重疊）證明「elitist 立即篩掉低分版本」不是必然：部分修補需要一連串相互依賴的編輯才兌現，因此要把「拿來用」與「拿來改」分開選，並讓弱模型累積的 skill 直接給強模型復用（Luna +10.5pp）。MetaSkill-Evolve 的 ΔU≤0 不進 archive 是較保守的對應做法。（條目 16）

## 四、沒查到的維度（收尾）

- **未找到一手對話材料**：沒有找到六位作者關於 MetaSkill-Evolve 的訪談、Podcast、問答、會後 Q&A 文字稿；唯一找到的公開演講是 Yunpu Ma 的 Huawei Snow Mountain Summit 紀錄（僅照片與標題），**幻燈片 PDF、影片、逐字稿均未找到**。
- **未找到作者對 H=2 / η=(1.0,0.5,0.25) / 五 agent 分工的口頭解釋**：這些只能從論文 Appendix D、§1、§3.5、§4.4 還原，沒有「作者為什麼這樣選」的額外發言。
- **未找到官方程式碼、專案頁、poster、tutorial、slides、colab demo**；ICLR 2026 “AI with Recursive Self-Improvement” workshop 的公開議程中也**沒有** MetaSkill-Evolve 的口頭或 poster 條目（我讀了 https://iclr.cc/virtual/2026/workshop/10000796 的全部投稿列表）。
- **未找到 Zefeng Wang、Minxi Yan、Jinhe Bi、Volker Tresp 個人層面的公開演講／blog**；Zefeng Wang 在 TRESP Lab 頁面只有 LinkedIn 連結，Minxi Yan 未出現在 MCML 作者頁的個人連結中。
- 第三方 YouTube 影片（`youtube.com/watch?v=bivxfU62QDQ`）與 alphaXiv Audio 是**自動生成論文導讀**，不是作者的對話或演講，故未採為證據；LinkedIn 上 Dr. Zhan Tang 的貼文是他人推薦，亦非作者發言。
- 依指示**未使用**知乎、微信公眾號、百度百科、百度知道。
