# 2026-12-08 — sculta-model 沉澱：本機3D建模工作流收斂為可重用技能

## 本機3D建模流程沉澱為 sculta-model 技能

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/sculta-model/SKILL.md` — v1.0.0 新建（orchestrator：build → verify → render → export）
  - `/home/josh/oskill/skills/sculta-model/references/recipes.md` — v1.0.0 新建（verified recipes：gear pair / flange / enclosure / bolt / mug）
  - `/home/josh/oskill/skills/sculta-model/evals/evals.json` — v1.0.0 新建（3 evals）
  - `/home/josh/oskill/skills/sculta-model/tests/baseline-notes.md` — v1.0.0 新建（RED-lite）
  - `/home/josh/oskill/self-developed.list` + `~/.config/skill-timer/self-developed.list` — allow-list SSOT += `sculta-model`
  - `/home/josh/oskill/SKILLS.md` — 重生（63 項）
  - `/home/josh/oskill/skills/task-changelog/` — 本日誌

### 變更摘要
1. 源頭：user 要求安裝 forma（後更名為 sculta）3D 建模技能並建置本機 3D 模型；上游 `wrong-nebula/sculta`（原 `forma`）SKILL.md §4 提供 verified recipes（spur gear pair、flange、enclosure、bolt、mug）。
2. 環境：rustup stable + `cargo build --release`（41s）→ `sculta 0.4.6` + `sculta-mcp`；MCP 4 tools（eval/inspect/tx/export）探測通過。
3. 實作：以 `sculta eval --strict --critique --scene` 實建兩齒輪傳動組（gear pair），strict 全數 PASS：`WT=ok NM=0 B=0`，`unit=mm`，產出 `gears.glb`（91K）/ `gears.png`（40K render）/ `gears.svg`（318K blueprint），exit 0。
4. 沉澱：新建 `sculta-model` v1.0.0 — orchestrator（選介面 → units → batch → strict → render/export → cleanup）+ references（recipes）雙層結構；SKILL.md 明示 engine SSOT 在父級 `sculta` skill，避免內容重述。
5. 治理閉環：`self-developed.list` allow-list += `sculta-model`；`SKILLS.md` 重生（63）；`bootstrap.sh` 掛載至 `.agents/skills`／`.opencode/skills`／`.claude/skills`；`check-governance.sh` → GOVERNANCE_OK failures=0；`audit_skill.py` → 0 findings / APPROVE-lean / drift OK。

### 驗證結果
- `cargo build --release`：PASS（sculta 0.4.6 / sculta-mcp 4.0M）
- `sculta eval --strict` gear pair：PASS（`WT=ok NM=0 B=0`，`unit=mm`）
- `sculta eval --strict` flange：PASS（`WT=ok NM=0 B=0`）
- `sculta-mcp` tools/list：PASS（`eval` / `inspect` / `tx` / `export`）
- `audit_skill.py sculta-model`：PASS（0 findings，APPROVE-lean）
- `audit_skill.py --verify sculta-model.sha256`：PASS（4/4 files match）
- `check-governance.sh`：PASS（GOVERNANCE_OK failures=0）

### 上下級鏈影響
- 上級 ← `sculta`（engine skill，SSOT）
- 下級 → 未建立下游 child；`sculta-model` 為 leaf orchestrator
- 雙向交叉引用：無（新技能尚無下游依賴）

### 待辦／已知限制
- evals 為 smoke-level（3 scenarios），未做完整 TDD 壓力情境。
- 本機模型 artifacts（`gears.glb/png/svg`）存於 `/tmp/opencode/sculta-check/`，非 skill 交付物範圍。
- `sculta-mcp` 的 `.blend` export 需本機 Blender bridge（`BLENDER_BIN`），未在本機驗證。

## 2026-12-08 — sculta-model 擴充：新增兩個本機3D模型與 recipes

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/sculta-model/references/recipes.md` — v1.0.0 → 內容擴充（新增 recipe §6 enclosure、§7 bolt）

### 變更摘要
1. user 要求「建置更多模型」；依 `sculta-model` workflow 以 `sculta eval --strict` 實建兩個新模型。
2. Model B（拋光中空外殼）：bevel → shell 順序正確，strict PASS（`WT=ok NM=0 B=0 g=0`）。
3. Model C（螺紋六角螺栓）：thread + add，strict PASS（`WT=ok NM=0 B=0 thread(2628)`）。
4. 兩 recipe 併入 `sculta-model/references/recipes.md`（§6、§7）。

### 驗證結果
- `sculta eval --strict` enclosure：PASS（`WT=ok NM=0 B=0 g=0 vol=2590`）
- `sculta eval --strict` bolt：PASS（`WT=ok NM=0 B=0 vol=896.496 thread(2628)`）
- `audit_skill.py sculta-model`：PASS（0 findings / APPROVE-lean）
- `audit_skill.py --verify sculta-model.sha256`：PASS（4/4 files match）

### 待辦／已知限制
- 兩模型 artifacts 存於 `/tmp/opencode/sculta-check/{enclosure,bolt}.{glb,png,svg}`。
- `sculta-mcp` `.blend` export 仍需本機 Blender bridge，未驗證。

## 2026-12-08 — sculta-model v1.1.0：模型商城演示工具規則沉澱

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/sculta-model/SKILL.md` — v1.0.0 → v1.1.0（新增「演示工具規則（模型商城）」；全文統一繁體中文）

### 變更摘要
1. user 要求「沉澱成技能規則」；依 `chain-skill` 閉環把模型商城演示工具的規則寫回 `sculta-model` 技能（規則 SSOT 在技能本身，Streamlit 通用規則仍引用 `toolkit-viz`）。
2. 新規則：2D → matplotlib only；3D → pyvista + panel（PYVISTA_OFF_SCREEN 先設 → pn.extension("vtk") → pn.pane.VTK(ren_win) → standalone HTML → st.iframe）；sidebar st.radio 選單一物件；單一物件以 st.tabs 四頁（3D／2D／Studio Render／Sculta-Pipe 腳本）；資產以 BASE 解析不依賴 cwd；失敗降級不編造。
3. 疑難排解新增 GLB 載入（trimesh Scene → geometry）踩雷。
4. 技能全文改為繁體中文（本機硬規則）。

### 驗證結果
- `audit_skill.py sculta-model`：PASS（0 findings / APPROVE-lean）
- `audit_skill.py --verify sculta-model.sha256`：PASS（4/4 files match）
- `check-governance.sh`：PASS（GOVERNANCE_OK failures=0）
- 模型商城 AppTest：PASS（4 分頁、切換 3 模型 0 例外）
- Streamlit health `/_stcore/health`：ok

### 待辦／已知限制
- VTK pane 以 CDN 資源嵌入（60KB）；離線環境需改 resources="inline"（約 5.4MB）。
- AppTest 不驗證瀏覽器內 VTK 互動（只驗證伺服器端無例外）。

## 2026-12-08 — 演示規則全數整合至 toolkit-viz（SSOT.F）；sculta-model 改為 hook

- **日期**：2026-12-08
- **類型**：refactor + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/toolkit-viz/SKILL.md` — 新增 SSOT.F「3D 模型演示（Sculta 模型商城）」＋觸發＋Related＋Logic check
  - `/home/josh/oskill/skills/sculta-model/SKILL.md` — v1.1.0 → v1.2.0（移除重複規則，改為 hook toolkit-viz）

### 變更摘要
1. user 指令：「演示規則全數整合至 toolkit-viz；若是需要 sculta-model 演示則需要 hook toolkit-viz」。
2. toolkit-viz 新增 SSOT.F（規則唯一來源）：2D → matplotlib only；3D → pyvista + panel（VTK pane → st.iframe）；sidebar st.radio 選單一物件；st.tabs 四頁；BASE 路徑解析；驗證後直接交付；位置慣例 ~/模型商城。
3. frontmatter description 與觸發條件新增「模型商城」「3D 模型演示」「sculta-model 演示」；Related 新增下游互指 sculta-model。
4. sculta-model v1.2.0：演示段改為「需要時 hook toolkit-viz」，不再維護第二份規則。

### 驗證結果
- audit toolkit-viz：69/100 HIGH 185 findings（與歷史基線相同：PE3 6 全在 data/ 快照、AS3 176 同在 data/；SKILL.md 2 項 LP3/AS3 為既有）→ verdict CAUTION（既有快照白名單，本次無新增）
- audit sculta-model：0 findings / APPROVE-lean
- `check-governance.sh`：PASS（GOVERNANCE_OK failures=0）
- SKILLS.md 重生：rows=64

### 待辦／已知限制
- toolkit-viz 的 data/ 快照既有 findings 仍需白名單 triage（非本輪範圍）。
