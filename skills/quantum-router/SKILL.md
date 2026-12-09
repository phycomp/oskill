---
name: quantum-router
description: >
  量子家族 parent / 單一入口：依目標把 request route 到既有 quantum-* child skill（QKD/PQC/ECC、qubit 架構/閘/視覺化、quantum ML、拓撲材料、低溫傳輸線），本身不重複 child 的領域規則；chain-skill 六階段閉環 + darwin-skill 進化規則（E0-E3 / 9 維 rubric / keep-revert 棘輪）。Use when the user asks about quantum computing, QKD, PQC, qubit, quantum circuit, quantum ML, topological insulator, or which quantum skill to use. 所有回覆／文件使用繁體中文（正體中文）。
version: "1.2.0"
user-invocable: true
---

# Quantum Router — 量子家族父節點 / 單一入口

> 2026-11-24 重構整合：以 chain-skill 六階段閉環 + darwin-skill 進化規則建立。quantum-router **只做「目標 → hook child」決策**，不重複 child 的領域規則；實際運算／解釋由 hooked child skill 承接。

## 1. Parent Node — 目標 → hook 決策（need-based predicate）

quantum-router 是 quantum 家族的 **parent / 單一入口**：使用者提出量子相關需求時先載本 skill，再依目標 hook 既有 child。判定依 **goal，不是 skill 名稱**；parent 不 inline child 步驟。

| Goal | Hook（既有 child） | Skip when |
|---|---|---|
| 量子應用情境／產業落地／use case／量子優勢映射／QKD+PQC 導入路線 | `quantum-applications` | 需要協定或演算法細節 → 再 hook 對應 child |
| 量子演算法／Shor／QAOA／QKD 協定／QKD 網路／形式驗證／最新 arXiv 研究 | `quantum-algo-qkd` | 僅單一密碼 primitive → 看下行 |
| 後量子密碼 ML-KEM／ML-DSA／Signal PQC／X3DH-PQC／Double Ratchet | `quantum-pqc` | 問 ECC 數學 → `ecc-crypto` |
| 橢圓曲線加解密／ECC 數學原理／PQC-QKD 教學 | `ecc-crypto` | 問 ML-KEM → `quantum-pqc` |
| 量子位元架構／Transmon／Fluxonium／Quarton／QPU 擴展／晶片製程／台灣量子佈局 | `qbit-arch` | 問邏輯閘操作 → `qbit-gate` |
| Qiskit 邏輯閘 selector／CNOT/Toffoli index 錯誤／Aer segfault | `qbit-gate` | 問 Bloch 球 → `qbit-viz` |
| Bloch 球／量子態演化／Qiskit 模擬視覺化 | `qbit-viz` | 問架構 → `qbit-arch` |
| Quixer／quantum transformer／QSVT／quantum NLP／quantum attention | `quixer-quantum-transformer` | — |
| 拓撲絕緣體／Berry 相位／Z₂／MnBi₂Te₄／Majorana／TI 材料 | `topological-insulator` | — |
| 量子低溫傳輸線／阻抗／熱負載／三視圖／串擾／多目標優化 | `generic-qcable`（`quantum-cryogenic-cable` 已 deprecated → replaced_by） | — |

### Need-based predicate 細則
- 一個 request 命中單一 goal → 只 hook 該 child，不廣播。
- 跨 goal（例：QKD + PQC 比較）→ 依序 hook，parent 只處理順序與銜接，不重複解釋。
- 命中 deprecated 技能（`quantum-cryogenic-cable`）→ 導向 `replaced_by` 目標，不與現役 child 並列。
- parent 不自行產出領域內容；children own their rules。

## 2. 既有本機 child 盤點（不另開發）

| Child | 位置 | 版本／狀態 | 角色 |
|---|---|---|---|
| `quantum-applications` | `.agents/skills` | 1.0.0／活動 | 應用情境／產業落地／能力映射；整合 QKD 與 Quixer |
| `quantum-algo-qkd` | `.agents/skills` | 活動 | 演算法／QKD／最新研究 |
| `quantum-pqc` | `.opencode/skills` | 1.0.0／活動 | 後量子密碼 |
| `ecc-crypto` | `.opencode/skills` | 1.0.0／活動 | ECC 數學／教學 |
| `qbit-arch` | `.opencode/skills` | 1.0.0／活動 | 位元架構／QPU／製程 |
| `qbit-gate` | `.agents/skills` | 活動 | 邏輯閘 selector／除錯 |
| `qbit-viz` | `.agents/skills` | 活動 | Bloch／態演化視覺化 |
| `quixer-quantum-transformer` | `.agents/skills` | 活動 | quantum ML／transformer |
| `topological-insulator` | `.opencode/skills` | 1.3.0／活動 | 拓撲材料／Majorana |
| `quantum-llm` | `.agents/skills` | 1.0.0／活動 | LLM 驅動量子／EM 計算 parent；hook `em-llm` |
| `innobiz-quantum` | `.opencode/skills` | 1.1.0／活動 | 量子／演算法／物理商業模式：QCaaS 定價、次系統與 HaaS、傳輸線驗證、低溫供應鏈、PQC/QKD、模擬量測服務化（商業面導流，技術面仍走 quantum-*） |
| `quantum-cryogenic-cable` | `.opencode/skills` | 2.0.0／**deprecated** | → `generic-qcable` |

- **不另開發**：既有 child 全部為本機技能；quantum-router 僅維護路由與整合，不重複領域內容。新增 `quantum-applications` 用於應用情境整合，並明確 hook `quantum-algo-qkd` 與 `quixer-quantum-transformer`。
- 跨家族：低溫傳輸線／熱負載 deeper 主題屬 `qcable-index` / `generic-qcable` / `heatload-*` 家族，明確父節點見 §5。

## 3. 功能集合（Function Set）

量子家族功能模組映射到 child：

1. **應用情境／落地** — `quantum-applications`（情境設計、成熟度評估、KPI/風險；整合 QKD + Quixer）。
2. **演算法／QKD** — `quantum-algo-qkd`（Shor／QAOA／QKD 協定／網路）。
3. **密碼學** — `quantum-pqc`（ML-KEM／ML-DSA／Signal PQC）+ `ecc-crypto`（ECC 數學）。
4. **位元／電路** — `qbit-arch`（架構／QPU）→ `qbit-gate`（閘）→ `qbit-viz`（Bloch／態演化）。
5. **量子 ML** — `quixer-quantum-transformer`（QSVT／quantum NLP）。
6. **拓撲材料** — `topological-insulator`（TI／Majorana／台灣生態）。
7. **低溫傳輸線** — `generic-qcable`（原 `quantum-cryogenic-cable` deprecated）。

## 4. 閉環六階段（chain-skill 風格）

1. **Plan** — 本 skill 與 quantum 家族盤點對齊（10 child goal 分群，含應用情境整合）。
2. **Code** — 本 SKILL.md + child skills 既有，不另開發。
3. **Test** — darwin-skill E0 體檢 + chain-skill Logic Consistency Check（goal→hook 無衝突）。
4. **Verify** — allow-list SSOT 同步（quantum-router 納入）+ hook 目標存在性驗證（10/10）。
5. **Review** — whole-branch review（native，no worker mechanism）。
6. **Close** — distill：Version Log + chain-skill Inventory + skill-router Available skills 同步。

## 5. Cross-family references（明確父節點）

| Target Family | Explicit Parent | 說明 |
|---|---|---|
| `qcable-index` / `generic-qcable` | `generic-qcable`（低溫傳輸線家族 parent） | `quantum-cryogenic-cable` deprecated → replaced_by |
| `sci-xxx` | `sci-router`（parent）→ `sci-sediment` | 文獻驗證／成果沉澱 |
| `viz-xxx` | `viz-router`（parent）→ `mindmap-viz` | Bloch／電路視覺化需求 |
| `skill-family` | `skill-family`（parent router） | 跨家族路由總入口 |
| `llm-router` / `quantum-llm` | `llm-router`（parent）→ `quantum-llm` → `em-llm` | LLM 驅動量子／EM 計算由 LLM 家族承接；本家族只處理量子本體知識 |

- 跨家族流程以 parent → hook chain 為序；每個 family 入口標註 parent，避免歧義。

## 6. Evolution — darwin-skill 進化規則

E0–E3／9 維 rubric／keep-revert 棘輪的規則單一來源為 `darwin-skill`。本 router 不重複其實作；需要進化時 hook `darwin-skill`，依它的流程執行。

## Version Log
- 1.2.0 — 2026-11-26：新增 `quantum-llm`（LLM 驅動量子／EM 計算 parent）child；§5 標註跨家族父節點 `llm-router → quantum-llm → em-llm`；本家族只管量子本體，LLM 驅動部分由 LLM 家族承接。
- 1.1.0 — 2026-11-25：新增 `quantum-applications`（應用情境）child；更新 goal→hook、功能集合與盤點；整合 `quixer-quantum-transformer` 與 `quantum-algo-qkd` 到情境路由。
- 1.0.0 — 2026-11-24：初始建立。以 chain-skill 六階段 + darwin-skill 進化規則重構 quantum 家族（9 child goal 分群，1 deprecated 導向 generic-qcable）；明確 parent/child、need-based predicate、跨家族父節點表、E0-E3 進化棘輪。

## Notes
- 使用者語言：繁體中文（文件 prose 以繁體中文為主）。
- no worker mechanism（native 執行）。
- allow-list 為 SSOT：quantum-router 納入改 allow-list 後同步 chain-skill / skill-router index tables。
- 不另開發重複領域 child；`quantum-applications` 為情境整合層，深度內容仍由既有 child 承接。
