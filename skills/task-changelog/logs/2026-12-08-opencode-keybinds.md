# 2026-12-08 — 沉澱 opencode-keybinds：OpenCode TUI 按鍵綁定編輯與除錯 SOP

## 沉澱 opencode-keybinds：OpenCode TUI 按鍵綁定編輯與除錯 SOP

- **日期**：2026-12-08
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `/home/josh/oskill/skills/opencode-keybinds/SKILL.md` — 新建
  - `/home/josh/.config/opencode/cli.json` — `input.move.left` 改為 `left,alt+h`
  - `/home/josh/oskill/skills/task-changelog/` — 本日誌

### 變更摘要
1. 背景：OpenCode TUI 中 `ctrl+alt+b` 沒有作用。
2. 診斷（依序排除）：
   - 有效設定：`ctrl+alt+b` 只綁 `input.move.left`；`session.page.up` 的預設替代鍵 `ctrl+alt+b` 已被使用者覆寫成只剩 `pageup`（覆寫是整值取代，不合併預設）。
   - 終端機：gnome-terminal 3.60 / VTE 0.84.3 沒有 `ctrl+alt+b` 快捷鍵；`us` layout 無 AltGr；X11 無 WM／輸入法攔截（無 Hyprland bind）。
   - 送鍵編碼：VTE 不支援 kitty keyboard protocol（`libvte` 無相關字串），`Ctrl+Alt+字母` 以舊式 `ESC + Ctrl-字母`（`^[^B`）送出，序列歧義 → TUI 無法穩定命中 `ctrl+alt+b`。OpenCode 本身有 kitty keyboard 支援（binary 含 `kitty_keyboard`／`enableKittyKeyboard`），但 VTE 不協商就用不到。
3. 修正：`input.move.left` 改為 `left,alt+h`（Alt 以 ESC 前綴送出，無歧義；`alt+h` 亦無預設衝突）。cli.json 會被 TUI 監看，即時生效。
4. 沉澱：把「有效設定 → 情境 → 終端機送鍵（`cat -v`）→ 佈局/WM 排除 → 選擇可靠鍵 → 驗證」寫成技能 `opencode-keybinds`。

### 驗證結果
- `python3 -m json.tool ~/.config/opencode/cli.json` → JSON OK
- 治理：`SKILLS.md` rows=65、`bootstrap linked=3 skipped=192 missing=0 failed=0`、`GOVERNANCE_OK failures=0`
- commit：`186b1c0`（本機，未 push）

### 上下級鏈影響（若適用）
- 上級 ← OpenCode TUI 使用
- 下級 → 無（與 `touch-pad` 同屬終端/輸入周邊設定，但彼此獨立）

### 待辦／已知限制
- `alt+h` 尚未在真實 TUI 中由使用者實按驗證（本 agent 無法送鍵）。
- 若日後改用支援 kitty keyboard protocol 的終端機（kitty／foot／wezterm／ghostty），可再評估 `ctrl+alt+*`。
- push 至 `github.com/phycomp/oskill` 需使用者當次明確同意。
