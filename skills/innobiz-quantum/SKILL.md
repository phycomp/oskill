---
name: innobiz-quantum
description: 蒸餾「創新量子、演算法、物理的商業模式」主題：量子軟體/QCaaS 定價（per-shot/分鐘/保留時段/月訂閱）、QAOA/VQE 演算法服務與古典基線閘門、量子次系統（Cryo-CMOS 讀取、柔性互連）與 HaaS、量子傳輸線產學驗證（C1-C6 查核點/第三方量測 SOP）、低溫基礎設施供應鏈（稀釋制冷 vs ADR/cADR、鈮/氦風險、台灣 FPC 轉型）、PQC 遷移服務（CBOM盤點/FIPS 203-205）與 QKD 利基通路、物理模擬/量測顧問服務化（Q-Sim/Q-Test、Meep/FDTD、HPC混合架構）。Use when user asks about 量子商業模式, quantum business model, QCaaS, quantum cloud pricing, QAOA 商業化, cryo-CMOS 市場, 量子次系統, HaaS, 量子傳輸線 商業, 稀釋制冷 市場, Bluefors, Kiutra, ADR, PQC 遷移服務, 後量子密碼 商業模式, QKD 通路, 量子模擬服務, 量測服務, 護城河, moat, innobiz-quantum, or topic-distill outputs from /home/josh/三目錄/ （量子相關目錄）.
version: 1.1.0
allowed-tools: Read, Grep, Glob
---

# Innovative Quantum Business — 創新「量子、演算法、物理」商業模式

本技能由 `topic-distill`（S1-S5）從 `/home/josh/三目錄/` 量子相關目錄（03 傳輸線與線材、04 量子計算總覽、02 低溫與熱負載/09 專利與商業文件、07 量子信息與讀出、13 量子密碼與安全、10 軟體與工具鏈）蒸餾產出（本機發現 126 檔，深讀核心商業檔 7 份），聚焦量子/演算法/物理三軸的商業模式與通路。蒸餾檔為路由與摘要，定量數字（費率、市占、市場規模）須回讀原始來源或官方文件，並註明口徑與檢索日。

## 快速路由

| 需求 | 讀這份 |
|------|--------|
| 子主題地圖、來源映射、跨主題結論與護城河總表 | `references/00_主題總覽.md` |
| 量子軟體/QCaaS 定價單位、平台產品化、QAOA 基線閘門 | `references/01_量子軟體演算法與QCaaS商業模式.md` |
| 次系統三層產品（ASIC/讀取/柔性互連）、HaaS 定價、BMC、資金與里程碑 | `references/02_量子次系統與HaaS商業模式.md` |
| 8 通道柔性傳輸線 C1–C6 查核點、量測鏈、SOP 背書路徑 | `references/03_低溫傳輸線與柔性互連產學驗證.md` |
| 稀釋制冷寡頭 vs ADR/cADR、供應鏈三段、鈮/氦風險、台灣轉型機會 | `references/04_低溫基礎設施與供應鏈版圖.md` |
| PQC 遷移工程（CBOM/優先序/上線）與 QKD 利基通路、NIST 時程 | `references/05_量子安全PQC遷移與QKD通路.md` |
| Q-Sim/Q-Test/Q-Design 服務層、模擬-量測閉環、HPC 混合通路 | `references/06_物理模擬量測與顧問服務化.md` |

## 使用須知（鐵律）

1. **溯源與口徑**：價格、市占、市場規模、毛利率須註明來源性質與基數（官方定價頁／廠商簡報宣稱／市調機構口徑）；Cryo-Stack 的市場與營收數字為募資簡報目標，非實績，不可當定案引用。
2. **爭議標註**：量子優勢（如 QAOA）、市占口徑（如稀釋制冷 >70% 說法）、未定案標準（FN-DSA/HQC 草案）必須附註爭議狀態與檢索日期，不得當定案事實。
3. **演算法誠信閘門**：演算法服務報價前須先與古典基線（求解器/啟發式）同題對照；無基線對照不宣稱加速優勢（見 01 實作方法）。
4. **驗收綁查核點**：硬體/量測類合作以「產出文件＋驗收單位＋日期」定義查核點（C1–C6 模式），並以第三方量測建立背書資產。
5. **護城河檢核**：沿用 `innobiz-market` 鐵律第 5 條——辨識壁壘來源（資料/量測資產、切換成本、供應鏈、合規時程、稀缺環境）、評估可持續性與侵蝕風險；無證據標「假說」。

## 來源範圍

- 主來源：`Cryo-Stack 量子次系統商業模式.pptx`、`量子創新軟體商業模式.docx`、`量子傳輸線計劃書.docx`（及同內容副本 3 份，md5 不同已標明）、`ADR市場佔有率.odp`
- 輔來源：`13_量子密碼與安全/` 全套、 `QAOA演算法.odp`、 `07_量子信息與讀出/`、`06_量子電路與調控/`
- 背景（僅接口引用）：三目錄量子相關其餘 ~100 檔；`em-llm`/`quantum-llm` 技術鏈
- 網路充實檢索日：2026-12-09（見各子主題「網路充實」段，含官方定價頁、NIST、Delft 型錄、OECD/ERCIM 綜述）

## 演示工具

- Streamlit 展示 app：`demo/`（`app.py`＋`src/data.py`＋`src/views/topics.py`，同源讀 `references/`，sidebar radio 列 7 檔）；主題影片 EP01 見 `demo-video/README.md`（https://youtu.be/I839foBunNc，public）。
- 啟動（複用 innobiz-market demo 的 uv venv，或自建）：`uv venv .venv && uv pip install --python .venv/bin/python streamlit && .venv/bin/streamlit run app.py --server.port 8531`
- 驗證（2026-12-10）：AppTest 7 主題可切換、零例外；`/_stcore/health` 回 `ok`。架構符合 toolkit-viz SSOT：單一入口、無 `pages/`、sidebar 列子主題。
- toolkit-viz 平台索引 `data/topics_index.json` 已含本技能 7 檔（2026-12-10 補列；其 `collect_topics.py` 仍硬編舊主機路徑，勿直接執行）。

## 與其他技能的關係

- `innobiz-market`：AI 情境商業模式母技能；本技能為其量子/物理 sibling，共用護城河檢核鐵律，B2B/產學框架見其 04。
- `topic-distill`：本技能產製流程來源（S1 本機發現→S2 聚類→S3 蒸餾→S4 網路充實含實作方法沉澱→S5 沉澱）。
- `quantum-router` / `quantum-llm` / `em-llm`：技術面路由與模擬執行面；本技能只做商業模式與通路，不重複 solver/模型細節。
- `qbit-viz` / `qbit-gate`：演算法演示面，可接 01 的實作方法。

## 版本

- 1.1.0（2026-12-09）：六子主題第二輪網路充實（官方定價損益平衡、冷端控制競爭者、Delft 規格基準、Bluefors 保固值與氦-3 長約、QKD+PQC 商用實證、Hyperion 市場調查），各檔新增「網路充實（第二輪）」段。
- 1.0.0（2026-12-09）：初版。由 topic-distill S1-S5 從 `/home/josh/三目錄/` 量子相關目錄蒸餾，含 6 個子主題（QCaaS/演算法、次系統與 HaaS、傳輸線產學驗證、低溫供應鏈、PQC/QKD、模擬量測服務化）與 2026-12-09 網路充實。
