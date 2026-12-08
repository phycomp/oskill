# 2026-12-08 — 沉澱 assign-box：Simular box 任務指派技能

## 沉澱 assign-box：Simular box 任務指派流程

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/assign-box/SKILL.md` — 新建 v1.0.0
  - `/home/josh/oskill/skills/task-changelog/` — 本日誌

### 變更摘要
1. 背景：Simular 提供「box」(雲端 Linux 桌面 + Chrome + shell,agent 透過 MCP `https://mcp.box.simular.ai/mcp` 駕駛),OpenCode 可透過 plugin / MCP 接入。
2. 過程：以 OpenCode 為入口完成 box 設定 —— plugin `@simular-ai/opencode-box@0.1.1` 載入失敗(export 格式與 OpenCode 2.x `Plugin.define({id, setup})` schema 不符)；改用官方 MCP 路徑(`opencode mcp add box --global --url https://mcp.box.simular.ai/mcp`)成功註冊,`opencode mcp list` 顯示 `box needs authentication`。
3. 沉澱：將 box task assignment 流程(offload → monitor → back、doctor/auth、gotchas)整理成新 skill `assign-box` v1.0.0。
4. 驗證：治理 `GOVERNANCE_OK failures=0`、`bootstrap linked=3 skipped=189 missing=0 failed=0。

### 驗證結果
- check-governance：OK（GOVERNANCE_OK failures=0）
- bootstrap：LINKED（含新技能 assign-box）
- opencode mcp list：`box needs authentication`(註冊成功,待 OAuth)

### 上下級鏈影響（若適用）
- 上級 ← Simular box / OpenCode MCP 生態
- 下級 → box task execution(由 box agent 完成)

### 待辦／已知限制
- box MCP 尚未完成 OAuth(sign-in)；`opencode mcp auth box` 或 TUI `/mcps` → box → sign in。
- `@simular-ai/opencode-box` plugin 新版(0.2+?)或 OpenCode 新版 API 可能修正載入問題,屆時可切回 plugin 路徑。
- 尚未執行任何實際 task 的 offload/back 端到端測試。
