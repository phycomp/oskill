---
name: dev-skill
description: >
  技能開發編排 SOP：從零建立新技能並同時建立 parent-child 鏈、同步 allow-list／交叉索引／changelog 的一條龍流程。
  Use when 要把一個開發工作流（如「skill-family 建 parent + chain-skill 建 parent-child 鏈」）沉澱成可重用技能、
  要一次建立一組相關技能（parent + child）並完成治理同步、或要把「建立技能＋建鏈＋索引同步」封裝成標準流程。
  本身不重述 skill-family／chain-skill／impl-skill 的領域規則，只做步驟編排與 hook。
  All replies/output documents use 繁體中文（正體中文）.
version: "1.0.1"
---

# Dev-Skill — 技能開發編排 SOP

> 起源：2026-11-26 實際執行的兩個指令——`1.skill-family llm-router`、`2.chain-skill quantum-llm, em-llm`。
> 本技能把那次「建立 parent → 建立 parent-child 鏈 → allow-list／交叉引用同步 → changelog → 交付前核對」的流程固化為可重用 SOP。

## 1. Overview 與定位

本技能處理的是**「一次建立一組相關技能」**的編排，不是單一 `SKILL.md` 的寫作本身。它是一位 orchestrator：**hook 既有技能完成原子能力，不重述它們的規則**。

### 與相鄰技能的邊界（不要混用）

| 技能 | 負責 | 不負責 |
|---|---|---|
| `impl-skill` | 從已完成工作沉澱**單一**技能的通用做法（RED-lite → GREEN → 驗證） | 多技能一次建立、父子鏈、治理同步 |
| `skill-crud` | 技能生命週期 C/R/U/D 單一入口 | 一次建立一組＋建鏈的編排 |
| `chain-skill` | review/refactor **既有**技能成 parent-child 鏈、六階段驗證 | 從零建立新 SKILL.md |
| `skill-family` | 家族 router（goal→hook）＋repo sync SSOT | 單次開發的步驟順序 |
| **dev-skill（本技能）** | **建立新技能＋同時建 parent-child 鏈＋allow-list／交叉索引／changelog 同步的編排** | 重複上述技能的領域規則 |

判斷：`請求 = 把「建 skill + 建鏈」的流程本身沉澱` → 用本技能；`請求 = 把某次具體工作做成一個 skill` → `impl-skill`；`請求 = 重構既有技能鏈` → `chain-skill`。

### 禁止分岔宣告（唯一入口）

**本技能是「一次建立一組技能＋建鏈＋治理同步」的唯一入口**。child 技能（`skill-family`、`chain-skill`、`task-changelog`）不得被直接 description 命中而繞過本編排；除非本技能明確 hook，否則不得自行展開 D0–D6 流程。

- 反向錨點：child SKILL.md 應標 `Entry: 由 dev-skill hook`（`skill-family`／`chain-skill` 已各自的契約或索引宣告歸屬）。
- 唯一性檢查：任何新編排技能若宣稱涵蓋「建 skill＋建鏈＋索引同步」，須先與本技能比對；重複持有 D0–D6 全文即視為分支，須收斂為 hook。

## 2. When to Use / Not for

**Use when**
- 使用者說「把『skill-family 建 parent + chain-skill 建鏈』沉澱成技能／封裝成流程」。
- 要一次建立一組相關技能（parent + child）並讓所有索引／allow-list 一致。
- 要建立新的家族 parent 並同時掛起既有或新建的 child。
- 要把一次已成功的技能建立流程固化成可重用 SOP。

**Not for**
- 單一技能的一般寫作 → `impl-skill` / `writing-skills`。
- 修改／重命名既有技能 → `rev-skill`（外 install／publish 仍走 `audit-skill`）。
- 純重構既有技能集合 → `chain-skill` / `refactor-skill`。
- 僅查資料、純對話。

## 3. Core Workflow（D0–D6，按序，不得跳步）

### D0 — 拆解請求
把使用者指令拆成：(a) 要建立的 parent 清單、(b) 要建立的 child 清單、(c) 鏈方向、(d) 是否涉及既有技能的交叉引用更新。
> 範例還原：`llm-router`（parent）、`quantum-llm` + `em-llm`（child）、鏈 `llm-router → quantum-llm → em-llm`。

### D1 — 目標位置與命名
- 目標檔：`~/.agents/skills/<name>/SKILL.md`（跨 runtime 重用）。
- **allow-list 是 SSOT**：`~/.config/skill-timer/self-developed.list`（由 `skill-timer` 擁有）。先確認名字是否已存在，避免重複建立。
- description 用 `Use when...` 開頭、只列觸發條件、繁體中文；與既有技能描述比對避免觸發詞重疊。

### D2 — 建立 parent skill（hook `skill-family`）
- 若新技能是家族入口／parent：依 `skill-family` 的 parent 職責建立——只做 goal→hook 決策，**不 inline child 的規則／端點／憑證／模型 id**。
- parent 的 child 表、Need-based predicate、Version Log 要與實際鏈一致。
- 不要自行 invent 一套 router 規則；hook `skill-family`，不重述其六階段與 repo sync rule。

### D3 — 建立 parent-child 鏈（hook `chain-skill`）
- 依 `chain-skill` 的 parent-child 設計與六階段閉環（Usage scenario → Strict logic → Doc compliance → Code compliance → Need-based hook → Validate）建立鏈。
- **parent 只做 goal→hook→見證**，child owns 領域規則（solver／CLI／backend／憑證等寫在 child）。
- 更新 `chain-skill` 的技能表與 parent-child chains、Notes、Logic check／inventory。

### D4 — allow-list 與交叉索引同步
逐項同步，避免單點遺漏（角色分工見 `~/oskill/SSOT.md` §2）：

| 目標 | 動作 |
|---|---|
| `~/.config/skill-timer/self-developed.list` | 註冊所有新技能（治理判定 SSOT，先改這裡） |
| `~/oskill/self-developed.list` | 與母本同名同序（單一清單的鏡像） |
| `~/oskill/SKILLS.md` | 重跑 `skills/../scripts/gen_skills_table.py` 或等價程序，列數＝掛載筆數 |
| `skill-family/SKILL.md` §0 index／§1 Routing／Cross-family／Version | 加新技能列與 hook 關係 |
| `chain-skill/SKILL.md` 技能表／chains／inventory | 加 parent-child 鏈 |
| 相關家族 router（如 `quantum-router`） | 加 child 列、跨家族鏈、frontmatter version |
| 新技能彼此 | 雙向交叉引用（parent 指向 child、child 標 parent） |

### D5 — 治理規則（2026-11-26 裁決）
- **本機 develop／update 技能不需 hook `audit-skill`**；外部 install／publish／re-review baseline 仍強制完整安全閘。
- 修改既有技能（非新建）走 `rev-skill` 紀律；需要 report／manifest 時才直接呼叫 canonical `audit_skill.py`。
- 所有回覆／註解／文件使用繁體中文（正體中文）。
- 憑證不落 repo／文件／日誌；未明確要求則不 commit／不 push。
> 註：`envprof-evolve` 的 G2 **已收斂**（2026-11-30）為與本裁決一致：本機 develop 不 hook，外部 install／publish／re-review baseline 才跑 canonical `audit_skill.py`；舊「develop/update 仍須跑」表述已移除，無雙重來源。

### D6 — 異動日誌與交付前核對（hook `task-changelog`）
- 依 `task-changelog` 寫一筆：`logs/YYYY-MM-DD-<slug>.md`，並同步 `references/log-index.md` 與 `CHANGELOG.md`。
- 交付前重新開檔核對：索引連結指向存在的檔案、標題一致、欄位如實、雙向交叉引用對帳。

## 4. Hook 清單（need-based predicate）

| Goal | Hook |
|---|---|
| 建立家族 parent／goal→hook 決策 | `skill-family` |
| 建立 parent-child 鏈／六階段驗證 | `chain-skill` |
| 判定「自行開發」／註冊 allow-list | `skill-timer`（`self-developed.list` SSOT） |
| 修改既有技能 | `rev-skill`（本機 develop 不 hook `audit-skill`） |
| 寫異動日誌 | `task-changelog` |
| 外部 install／publish／re-review | `audit-skill`（完整安全閘） |

Hook 必須有對應 goal；無對應 goal 的 hook 是違規（徒增成本、模糊 ownership）。

## 5. 驗證（交付前核對清單）

- [ ] 新技能檔存在，frontmatter `name`／`description`／`version` 齊全且繁中。
- [ ] parent 未 inline child 的規則／端點／模型／憑證；child owns 領域規則。
- [ ] allow-list 已註冊所有新技能（SSOT）。
- [ ] `skill-family`／`chain-skill`／相關家族 router 的索引、chains、Version 已同步。
- [ ] 雙向交叉引用對帳：parent 指 child、child 標 parent。
- [ ] `task-changelog` 三件套（日誌／index／CHANGELOG）齊全且標題一致、連結有效。
- [ ] 無憑證字面值外洩；無未授權 commit／push。
- [ ] 本機 develop 未誤 hook `audit-skill`（外部情境除外）。

## 6. Common Mistakes（觀察到的坑）

1. **只建立 SKILL.md 就交付**：漏了 allow-list 註冊與交叉索引同步，導致 skill-family／chain-skill 的儀表板與 allow-list 不一致。
2. **parent 重述 child 規則**：把 backend／端點／模型 id／憑證寫進 parent，違反「parent 只做 goal→hook」。
3. **本機 develop 誤 hook `audit-skill`**：2026-11-26 後本機開發不需此閘；只有外部 install／publish／re-review 才強制。
4. **allow-list 與索引不同步**：allow-list 是 SSOT，須先改它再同步索引表；不可反向。
5. **忘記 changelog 三件套**：寫了日誌卻漏 `log-index.md`／`CHANGELOG.md`，視為未完成交付。
6. **與 impl-skill 混用**：把「一次建立一組＋建鏈」當成單一 skill 沉澱，漏掉鏈與治理同步。

## 7. Version Log

- **v1.0.1（2026-12-07）**：D4 同步清單補上鏡像清單（`~/oskill/self-developed.list`，與母本同名同序）與 `SKILLS.md` 重生成步驟；治理規則集中到 `~/oskill/SSOT.md`。
- **v1.0.0（2026-11-26）**：初版。固化 2026-11-26「`skill-family llm-router` + `chain-skill quantum-llm, em-llm`」流程為 D0–D6 編排 SOP；確立與 `impl-skill`／`chain-skill`／`skill-family`／`skill-crud` 的邊界；寫入「本機 develop 不 hook `audit-skill`」治理裁決。
