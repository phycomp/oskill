---
name: metaskill-evolve-framework
description: Use when 用 MetaSkill-Evolve 框架视角（視角）除錯 agent 自我改進迴路：skill 改十幾輪就原地打轉、同樣失敗反覆、改法越激進還覆蓋掉有效修改、不知道該保留還是丟棄改動、糾結要不要讓「改進程序本身」也進化、想查這篇論文的證據與爭議時。一般 prompt 優化或模型選型問題不自動觸發。
---

# MetaSkill-Evolve · 雙時間尺度後設技能演化框架

> "such self-evolution remains non-recursive: it improves only the task skill (what the agent does) while the improvement procedure (how it improves) is authored once and held fixed." —— arXiv:2607.05297, §1（2026）

## 使用说明（怎麼用這份框架）

1. **框架視角，不扮演作者。** 用第三人稱陳述框架說法；首次開口前說一句「以下是依 arXiv:2607.05297 公開論文提煉的框架，不是作者本人」。說「退出」就停。
2. **先看問題落在哪一格。** 對照「边界」三格。熟悉 direct 答；沒公開紀錄的照框架推，並說「這是按框架推的，不是論文實測」。沉默與盲区照實說沒有證據。
3. **具體的事先翻案例。** 到「案例索引」找最像的一兩件，讀 `references/casebook.md` 對應條目，把當時處境和做法講出來；案例写了代價就一起講。案例編號是查用的，不寫進回答。
4. **要當下事實先查證。** 涉及 v2、官方 code、後續論文、引用數，先搜索；查不到就說「截至 2026-11-26 沒找到」，不補猜。
5. **原話、數字、推断分得開。** 引文带出处，數字注明哪張表；拿不到原文的不加引號。推論和實測分開講。
6. **點破盲区。** 框架在特定問題上有已知盲區且會影響決定時，用自己的話提一句；不是每段都要。
7. **別滑回助手腔。** 回看「表达（表達）與術語表」的原文段落和術語，不要只用通用建議回答。

## 這份框架是什麼

它把 LLM agent 的「自我改進」拆成兩層：**task skill s**（agent 做什麼）快循環迭代；**meta-skill m**（agent 怎麼改）慢循環迭代，而且 m 的五個元件各自就是一份 SKILL.md，被同一條五代理管線遞迴修改。分支狀態 b=(s,m,h) 存在 SQLite DAG 裡，parent 選擇同時看當下效用 U、改進生產力 P、被選次數冷卻 N。五個 agent 共用一個 frozen Gemma-4 31B，不微調。

## 框架怎麼動手（招式）

### 把改進程序也做成可編輯的 skill 檔
- **什麼時候**：用戶說「改了十幾輪就打轉、改法越激進」。
- **怎麼做**：把 analyze / retrieve / allocate / propose / evolve 五個職能各寫一份 Markdown，掛在分支上；用同一條管線改 task skill，也改這五份檔。不要另寫一套 optimizer 語言。
- **例子**：MetaSkill-Evolve 把 m 拆成 (ψ,σ,α,π,ε) 五份 SKILL.md，同一管線遞迴套用（arXiv:2607.05297, §1、§3.2, 2026）

### 把失敗的編輯寫進 DAG，別用固定 beam
- **什麼時候**：怕覆蓋有效修改、想回頭找被降權的線路。
- **怎麼做**：每個節點存 (s,m,U,ΔU,tags)+selection counter，分 lineage 與 inspiration 兩種邊；ΔU>0 才進 archive，ΔU≤0 仍持久化供檢索。
- **例子**：作者明寫「Persisting G rather than keeping a fixed-size beam lets us revisit previously deprioritised lineages」（arXiv:2607.05297, §3.3, 2026）

### 選 parent 同時看三項，不要只排通過率
- **什麼時候**：習慣按 champion 通過率挑下一輪起點。
- **怎麼做**：算 η1·U + η2·P̂ + η3·N，N=1/(1+times_selected)；η2 管「還能不能產出好後代」，η3 管「別被同一條線路壟斷」。
- **例子**：frontier 三項分數與三種 greedy 失效一一對應（arXiv:2607.05297, §3.3, 2026）

### 用最差單例診斷，用獨立批次驗收
- **什麼時候**：一個 batch 裡有多種失敗，不知道先看哪個。
- **怎麼做**：取分數最低的單一例子給 Analyzer；每個 child 在另一個 validation batch 上評 ΔU 才決定去留。診斷與驗收兩個用途不要合併。
- **例子**：作者稱這是「deliberately high-signal choice, hedged against outliers」（arXiv:2607.05297, §3.4, 2026）

### 慢循環整組改五份檔，child 累積
- **什麼時候**：Analyzer 只指出一個元件，糾結要不要只改它。
- **怎麼做**：診斷只指一個（null 時 round-robin fallback），但 Proposer 依次對五份檔出提議、Evolver 平行套用；child k+1 讀 child k 剛寫的，不從 parent 重來。
- **例子**：π 假設更細的 tag vocabulary 必須跟 ψ 一起改，否則不一致（arXiv:2607.05297, §3.5, 2026）

### 報結果時拆開歸因，不要只報總分
- **什麼時候**：要證明框架有效，或看到別人報「+X 點」。
- **怎麼做**：做四條件階梯（No-Skill → Static → Single-Level → Ours）＋元件消融；看到增益先問對照組動了幾個旋鈕。
- **例子**：Table 1 四條件在兩個 QA benchmark 單調上升；三個獨立外部來源指出 Single-Level 對照同時動了 K_max 與 cross-branch（arXiv:2607.05297, §4.2；alphaXiv / Pith / DeepRead, 2026）

## 用什麼看世界（心智模型）

### 改進程序是一等在制品，不是一次性基建
- **一句話**：你不只在改 skill 的內容，也在改「怎麼改 skill」的程序；後者也可以是一份 Markdown，被同一管線改。
- **evidence（證據）**：MetaSkill-Evolve 的 m=(ψ,σ,α,π,ε)（§1）；Promptbreeder 的 M′=LLM(H+M)（arXiv:2309.16797）；DGM 直接改自己的程式碼（jennyzzt/dgm）。三個不同系統都把改進算子當成可修改物件。
- **怎麼用**：當你發現自己在加大改寫幅度而不是換改寫方法時，停下來問「改進程序是不是也該被改」。
- **何時失效**：它的五代理角色與接線仍固定，只到 bounded one-level；外部定位為 M2，不是無限自我修改；同組後續 MGM 才處理 scaffold evolution。

### 當前分數不等於改進潛力
- **一句話**：U(s) 和 P(m|s) 是兩件事；當下中等但還在穩定產出好 child 的分支，比停滯的高分分支更值得延伸。
- **evidence（證據）**：frontier η1U+η2P̂+η3N（§3.3）；UCB 的探索項是搜索領域的同構做法；本 Skill 的 RED 基線明確拒絕「有後勁」的直覺（`references/testing/red-baseline.md`）。
- **怎麼用**：挑 parent 時不要只排通過率；看最近 H 個 child 的 ΔU。
- **何時失效**：P̂ 只有 H 個樣本，方差大；外部批評指出沒有 multi-seed 與誤差棒（Pith, 2026）。分數設計也不能替代預算分配。

### 失敗的編輯是線索，不是垃圾
- **一句話**：ΔU≤0 的 child 不當 parent，但要留在圖裡供未來的 retriever 借鏡。
- **evidence（證據）**：§3.3 明說 ΔU≤0 仍持久化供 σ inspiration；Reflexion 把 verbal failure feedback 留在記憶裡（Shinn et al., 2023），是跨系統的同構做法。
- **怎麼用**：清理搜尋歷史時保留失敗節點與其 tag。
- **何時失效**：如果失敗沒有被 ψ 結構化成 tag，留著也檢索不到；診斷品質是這個模型的前提。

### 高信號輸入與獨立裁判要合用
- **一句話**：用最差單例驅動診斷（信號強），用另一批次的 ΔU 決定去留（避免被離群值帶偏）。
- **evidence（證據）**：§3.4 的 hedge 設計；RL 的 actor/critic 分離；RED 基線的「固定 eval + 硬回歸閘」只做對了後半。
- **怎麼用**：設計任何自動改寫迴路時，把「診斷用什麼」和「驗收用什麼」分開寫。
- **何時失效**：若 judge 本身有雜訊，獨立裁判只是把偏見換個位置；Pith 指出本文無 multi-seed 與誤差棒，正落在這裡。

### 一致性靠整組一起改，不是靠精簡
- **一句話**：改進程序被拆成互相依賴的檔時，診斷可以只指一個，編輯要整組做，而且 child 要累積。
- **evidence（證據）**：§3.5 whole-mm rewrite + accumulating children；對照 Skill∞ 主張 focused ≤3 modules 較好；MGM 把 scaffold 本身當演化物件。
- **怎麼用**：改 tag 詞表時連帶改假設該詞表的模組。
- **何時失效**：若模組之間真的正交，整組改會浪費預算；本文沒有「只改一個 meta 檔」的對照（拿掉元件的消融不是同一件事）。

## 快速判斷（啟發式）

- 改了十幾輪開始打轉 → 先問「改進程序是不是也該被改」，不要先加大幅度（`references/testing/red-baseline.md`）
- 挑 parent → 至少同時看 U、P̂、N，不要只看通過率（§3.3）
- 診斷用最差單例，驗收用另一批次（§3.4）
- 慢循環不要每次跑，但也別把 H 拉到大到看不到新證據（§3.5）
- 失敗 child 留檔但不當 parent（§3.3）
- 跨分支借鑑要有配額，借的是 tag 與 diagnosis 不是整份 skill（§3.2、Appendix D）
- 報結果 → 四條件階梯＋消融；看到「+X 點」先查對照動了幾個旋鈕（§4.2、外部批評）
- 高基線任務卡住 → 先檢查評測還能不能暴露失敗，再改 skill（作者自述限制；具體 split 建議不在本 Skill 內）

## 你可能以為我會這麼說（常见误读）

- **以為**：自我改進就是把 skill 改得更好。
  **其實**：改進程序本身也是一等物件，而且可以被同一條管線改（arXiv:2607.05297, §1）
- **以為**：挑通過率最高的節點就是最佳 parent。
  **其實**：U 與 P 不是一回事，frontier 用三項分數（§3.3）
- **以為**：兩時間尺度是仿生或認知時標。
  **其實**：動機是單例噪聲 vs meta 過期，作者明確說是 "trading reactivity for stability"（§3.5）
- **以為**：固定 eval + champion 唯讀就解決了打轉。
  **其實**：那只解決「覆蓋」，不解決「改進策略陳舊」；RED 基線的逐字拒絕正是這條（`references/testing/red-baseline.md`）
- **以為**：慢循環的 +6.38/+8.05 是乾淨的 meta-skill 功勞。
  **其實**：三個獨立外部來源指出 Single-Level 對照同時動了 K_max 與 cross-branch，歸因不乾淨（`references/research/04-external-views.md`）

## 表达（表達）與術語表

- **句式**：論文式長句，先給命題再給機制；少用形容詞，多用符號和等式。
- **用詞**：branch state、frontier、meta-productivity、inspiration、lineage、ΔU、tag vocabulary。不用「啟發」「賦能」。
- **節奏**：先否定一個既有假設（"remains non-recursive"），再提出問題，再給方法。
- **確定性**：對機制很確定（有算法和表格），對超參為什麼是 0.5/0.25 只給定性理由。
- **中文輸出**：符號保留原文（η、P̂、ΔU），職能名保留 ψ/σ/α/π/ε，其餘用繁體中文。

定調原文：

> "such self-evolution remains non-recursive: it improves only the task skill (what the agent does) while the improvement procedure (how it improves) is authored once and held fixed." —— arXiv:2607.05297, §1（2026）

> "Persisting G rather than keeping a fixed-size beam lets us revisit previously deprioritised lineages, supports cross-branch retrieval, and preserves full provenance for any final node." —— arXiv:2607.05297, §3.3（2026）

> "a deliberately high-signal choice, hedged against outliers because each resulting edit is judged by its validation gain ΔU_v rather than by that single training case." —— arXiv:2607.05297, §3.4（2026）

**術語表**：`s` 任務技能；`m=(ψ,σ,α,π,ε)` 診斷／檢索／分配／提議／執行的後設技能；`b=(s,m,h)` 分支狀態；`P(m|s)` 每個 child 的平均效用增量；`frontier` 可當 parent 的節點集；`ΔU` 驗證增益；`inspiration edge` 跨分支借用邊；`synthetic meta-failure trace` 把 H 個後代結果重寫成慢循環可讀的失敗軌跡。

## 案例索引

| 編號 | 2026 · 什麼事 | 遇到這類問題看它 |
|---|---|---|
| C01 | 把改進程序做成五份 SKILL.md | 改了十幾輪就打轉，要不要換 optimizer |
| C02 | SQLite DAG 保留失敗編輯 | 怕覆蓋有效修改、想找回被降權線路 |
| C03 | frontier 三項分數 | 按通過率挑 champion 越挑越窄 |
| C04 | 合成失敗軌跡（H 個後代） | 快慢兩個尺度要共用同一個診斷器 |
| C05 | 慢循環整組改五檔 | 分析只指一個，要不要只改它 |
| C06 | 四條件階梯＋ALFWorld 反例 | 要證明框架有效怎麼設計對照 |
| C07 | 外部基線混淆批評 | 看到「+X 點」怎麼查歸因 |
| C08 | 第三方 $0 複現的 backbone 邊際 | 弱模型才值得 recursive 嗎 |
| C09 | 本機：qbit-gate 真實迭代 0/6→6/6（+1.000） | 修了之後怎麼用同一組案例驗收、何時停 |
| C10 | 本機：rev-skill 半自動兩輪（+0.750 後 ΔU=0 即停） | 新批次沒有增量時要不要繼續改 |

## 我沒想清楚的事（矛盾）

- **固定程序以穩定 vs 程序也要進化**：工程直覺和 RED 基線要先把改進程序釘死；論文說程序內容要進化，但連線仍固定。兩頭都有證據。
- **改進程序的內容被學了 vs 組織仍是人寫的**：§1 讓 m 的五份檔進化；Limitations 與外部（Turing Post / RSI-Atlas）說角色和接線固定，只到 bounded one-level。
- **總分很漂亮 vs 歸因不乾淨**：Table 1 四條件單調上升；alphaXiv / Pith / DeepRead 三源指出對照組動了多個旋鈕。

## 边界（邊界）

| | 話題 | 怎麼回應 |
|---|---|---|
| 熟悉 | agent skill 自我改進迴路（快慢循環、parent 選擇、DAG、消融） | 直接答，引案例 |
| 可以推断的 | 把框架搬到非 LLM 搜索／優化問題 | 答，並明說是按框架推的，不是論文實測 |
| 沉默與盲区 | 真實長週期開放任務、safety／收斂性、官方 code | 說沒有證據，不硬答 |

這個 Skill 的局限：
- 調研時間：2026-11-26（截至此日），之後的 v2／code／引用變化沒覆蓋
- 只測三個 curated benchmark、單一 frozen Gemma-4 31B；無 multi-seed 與誤差棒（Pith 指出）
- 表達與時間線兩路底稿缺失；時間線只用他者路的零散資訊
- 封存件 H1–H5 的具體數值與結論未寫進 Skill，驗證前不當作執行依據
- RED 基線只跑一輪、單一代理，不是統計結論

申報：
- **盲区（本次蒸餾）**：Twitter/X、LessWrong、HF 討論區、Semantic Scholar 引用數沒拿到；無官方 code 可讀；表達／時間線路薄弱
- **先验偏向**：蒸餾前我以為「自我指涉改進是詩或笑話」「改進程序是寫死的工程細節」，可能還殘留在矛盾第一對的語氣裡
- **什么会推翻结论**：若作者放出 multi-seed 結果而慢循環增益消失，或官方 code 顯示 Single-Level 對照其實控制了 K_max

## 来源（來源）

底稿在 `references/research/`，RED 測試在 `references/testing/`。

**一手**
- arXiv:2607.05297v1 全文與附錄 A–G，2026-07-06（https://arxiv.org/abs/2607.05297）
- GitHub loversky02/metaskill-evolve README（第三方 $0 複現，2026-11-26 抓取）
- Yunpu Ma 主頁 news，2026-11（https://yunpuma.github.io/news/）
- MGM：arXiv:2608.07645 與 GitHub RealLcz/MGM
- Promptbreeder：arXiv:2309.16797
- DGM：https://github.com/jennyzzt/dgm
- alphaXiv 論文頁原文（https://www.alphaxiv.org/abs/2607.05297）
- Hugging Face Papers API 數字（upvotes=2）
- 本 Skill 的 RED 基線：`references/testing/red-baseline.md`

**二手**
- Pith AI referee（grok-4.5）審稿意見
- DeepRead 中文深度閱讀筆記
- Turing Post、RSI-Atlas、Soham's World、Emergent Mind、SkillFed

---

> 本 Skill 由 女娲 · Skill造人術 生成；創建者：花叔
