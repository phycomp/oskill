# 01 量子軟體、演算法與 QCaaS 商業模式

> 蒸餾日期：2026-12-09
> 本地來源：`量子創新軟體商業模式.docx`（主）、`量子創新軟體商業模式.odp`（QCaaS/FTQC/Telecom 關鍵字）、`10_軟體與工具鏈/QAOA演算法.odp`

## 核心內容

### 1. 計費單位決定商業模式（網路充實查核，見下段）

| 計費單位 | 代表 | 適合賣給誰 | 本地對應 |
|---|---|---|---|
| 每分鐘 QPU 時間 | IBM Pay-As-You-Go $96/min 起、Flex $72、Premium $48（年最低 5,200 分鐘） | 有固定排程的研發團隊 | QCaaS 平台按 runtime 計費 |
| 每 task＋每 shot | AWS Braket $0.30/task＋依機型 $0.000425–0.08/shot | 探索期、電路淺的實驗 | 演算法服務按求解次數計費 |
| 整機時段保留 | Braket Direct $2,500–7,000/小時 | 校準敏感、趕 deadline 的實驗 | 專屬通道/優先佇列 |
| 月訂閱 | Azure Quantinuum $125–175K/月、IonQ $25K/月 | 企業長期專案 | 平台訂閱＋古典算力打包 |

**通路含義**：雲端巨頭（AWS/Azure/IBM）已把「多家 QPU 一個帳號」商品化（Braket 含 IonQ/IQM/Rigetti/QuEra/AQT）。獨立軟體商的活路不是再賣一次機時，而是賣機時之上三層：問題建模、專屬工作流（讀取/校準/低溫監控儀表板）、基線驗證報告。

### 2. 本地軟體平台範例（量子創新軟體商業模式.docx）

- 架構：Python Tornado＋TornadoUI 的超導讀取架構與可控低溫電子學軟體平台，含即時監控、脈衝控制、低溫系統管理、量子態讀取分析（WebSocket 推 IQ 雲圖）。
- 資料模型：`QubitConfig`（波形、時長 ns、取樣率 GSa/s）、`CryoStatus`（10mK/50K/4K 溫度、壓力、氦位、振動）——這正是可產品化的「儀表板＋控制層」，不是演算法本身。
- 商業對照：此類平台在 Cryo-Stack 版圖屬 Q-Sim（雲端模擬 $2K–10K/月，毛利 60–70% 宣稱），軟體訂閱毛利高於硬體，但需與硬體綁定才有護城河（見護城河段）。

### 3. 演算法層的誠實定價：先過古典基線

- QAOA（本機 ODP 引 PRL/Skoltech）：固定深度 QAOA 在隨機 MAX-SAT 上有 reachability deficit，加深改善但仍不足——「無通用 scaling advantage」是同行評議層級的限制聲明，銷售文宣不可略過。
- 可收費的演算法服務＝建模（問題→Ising/QUBO 的映射成本、約束懲罰設計）＋古典基線對照（SCIP/模擬退火/商用求解器）＋混合求解管線。客戶買的是「這題值不值得上量子、省多少」，不是加速比承諾。

## 實作方法（S4 沉澱）

1. **選計費單位前先算工作負載帳**：任務數 × shots × 演算法迭代次數，三家雲（IBM 命令行/Braket per-shot/Azure per-gate-shot＋最低額）各代入一次，再決定用哪種單位對客戶報價（檢索日 2026-12-09，AWS Braket Pricing 官方頁、Microsoft Learn Azure 定價頁）。
2. **QAOA/VQE 專案閘門**：(a) 先在模擬器跑通並與古典求解器同題對照；(b) 記錄 shots 預算、電路深度、解品質與古典 gap；(c) 無基線對照不報「優勢」結論（方法來源：Airbus×BMW 挑戰教訓、ERCIM 2026 綜述，見網路充實）。
3. **平台產品化檢查**：QubitConfig/CryoStatus 類狀態模型＋WebSocket 即時推播＝可訂閱儀表板；上線前把「監控/控制/分析」拆成可單獨計價的模組，避免整包綁死。

## 網路充實

> 檢索日期：2026-12-09；關鍵字：quantum cloud QCaaS pricing IBM Braket Azure 2025 2026、QAOA commercial limitations。

- **AWS Braket Pricing（官方）**：$0.30/task＋per-shot 依機型（Rigetti $0.000425、IQM Garnet $0.00145、IonQ Forte $0.08）；保留時段 $2,500–7,000/hr。深度免費、電路數收費——打包多電路進同一 task 可降費。
- **IBM Quantum Pricing / Microsoft Learn（官方）**：IBM $96/min（PAYG）至 $48/min（Premium，年底線 5,200 分鐘≈$249,600）；Azure Quantinuum 月訂閱 $125–175K、IonQ $25K/月；IonQ 在 Azure 為 per-gate-shot＋每程式最低額（Forte 開錯誤緩解最低 $168.20）。
- **OECD《Building business readiness for quantum computing》(2026-03)**：主流宣稱經古典對照後常被縮減；軟生態碎片化。支持「基線閘門」作銷售誠信設計。
- **ERCIM News (2026-09-25) / Lau (arXiv 2610.11759)**：QAOA 無一般 scaling advantage、實務 NP-hard 題目無 matched-resource 優勢定案；多數研究缺古典基線（57 項中 25 項無）。

**爭議標註**：費率為 2026 年官方頁快照，會變動；「量子優勢」用例宣稱（HSBC 交易試驗等）屬單一案例試驗，不得推論為普遍商業價值。

## 網路充實（第二輪）

> 檢索日期：2026-12-09；主題：官方定價分級的損益平衡點與 Hybrid Jobs 計費拆分。

- **IBM 官方定價頁（ibm.com/quantum/pricing）**：Open 免費（每月最高 10 分鐘）／Pay-As-You-Go $96/min（1 秒起購）／Flex $72/min（年最低 400 分鐘）／Premium $48/min（年最低 5,200 分鐘），On-Prem 報價制。
- **實作方法：分級切換點要自己算**。Flex 年底線 400×$72=$28,800，等於 Pay-As-You-Go 300 分鐘（300×$96）——年用量 ≤300 QPU 分鐘用 PAYG、>300 分鐘才值得 Flex；Premium 年底線 5,200×$48=$249,600。向客戶報「建議方案」時附此三線試算表（用量假設＋切換點），為可驗證的顧問交付物。IBM 另有 dry-run 機制：先報 RU 用量不扣額度，上線前可估帳。
- **AWS Braket Hybrid Jobs（官方定價頁）**：古典 instance 費用與量子 task 費用分開計（預設 ml.m5.xlarge，模擬器內嵌時併入 instance 時長）；以保留時段提交則不再加收量子費。**含義**：混合演算法專案報價須拆「古典迭代成本＋QPU 呼叫成本」兩欄，古典段常是大頭。

## 護城河檢核

| 護城河來源 | 可持續性 | 侵蝕風險 | 證據強度 |
|---|---|---|---|
| 工作流嵌入（監控/校準/讀取管線） | 中高：綁硬體狀態模型後切換成本高 | 中：雲廠原生儀表板 | 假說（本地有平台範例，無留存數據） |
| 問題建模與基線資料庫 | 中：每案累積映射經驗 | 中高：古典求解器同步進步 | 假說 |
| 多雲帳號/計費整合 | 低：巨頭已內建 | 高 | 網路查核：整合層正被平台吞噬，勿重押 |

## 與其他子主題的接口

- → `02_量子次系統與HaaS商業模式.md`：軟體訂閱（Q-Sim）在次系統廠商的版圖位置。
- → `06_物理模擬量測與顧問服務化.md`：QAOA 建模服務與古典模擬服務共用「基線對照」方法。
- → `innobiz-market/03`：AaaS usage/outcome 定價的一般框架。
