# 2026-12-09 — 沉澱 chrome-install：Flatpak 安裝 Google Chrome SOP

## 沉澱 chrome-install：Flatpak 安裝 Google Chrome 的範圍選擇、慢速監控與驗證

- **日期**：2026-12-09
- **類型**：feature + docs
- **涉及技能/檔案**：
  - `skills/chrome-install/SKILL.md` — 新建 v1.0.0
  - `skills/chrome-install/evals/evals.json` — 4 個情境
  - `self-developed.list`、`~/.config/skill-timer/self-developed.list`、`SKILLS.md` — 索引同步
  - `skills/task-changelog/` — 本日誌

### 變更摘要
1. 背景：本機安裝 `com.google.Chrome`（Flatpak）。首次以 `flatpak install -y flathub com.google.Chrome` 失敗，因 flathub remote 同時存在 system 與 user 兩份，`-y` 不會回答 scope 選擇題。
2. 解法：明確 scope → `flatpak install --user -y flathub com.google.Chrome`；共 7 個物件（runtime/locale/codecs + 主程式 162 MB）。
3. 過程觀察：線路僅約 64 kB/s，進度條 41%→46% 花 16 分鐘，一度誤判為卡住；改以「進程存活 + log mtime 持續更新」判斷仍在跑，最終完成。
4. 驗證：`flatpak list` 顯示 158.0.8127.107-1（user/flathub）、`flatpak run com.google.Chrome --version` 回 `Google Chrome 158.0.8127.107`、`~/.local/share/flatpak/exports/share/applications/com.google.Chrome.desktop` 存在。
5. 沉澱：新增 `chrome-install` v1.0.0 —— 決策表（Flatpak／AUR／chromium）→ scope 明確安裝 → 慢速監控 → 三指令驗證 → 疑難排解（locale/bsdtar、canberra-gtk、選單無捷徑、重裝、沙箱）→ 常見誤判。

### 驗證結果
- TDD 對照（iteration-1，4 情境 × baseline／with-skill）：
  - eval 1（scope + 非互動）：baseline PASS、with-skill PASS（非區分性，屬 reference 價值）
  - eval 2（進度看似卡住）：baseline PARTIAL（判斷正確但建議 Ctrl-C 重跑、查 `/var/tmp`）；with-skill PASS（ps + mtime，不 kill）
  - eval 3（三指令驗證）：baseline PASS、with-skill PASS（非區分性）
  - eval 4（原始錯誤訊息 → 下一步）：baseline PASS、with-skill PASS
  - 依 eval 2 失敗點補強：新增「進程消失 + mtime 停 >10 分鐘才算斷線，處置 `flatpak repair --user`」與 `~/temp` 政策。
- `check-governance.sh`：GOVERNANCE_OK failures=0（清單／索引 67=67／三目錄 symlink／無 broken link）
- `audit_skill.py`：10/100 LOW SAFE（2 findings，皆為說明文字中的 `sudo` 字樣與註解掉的 system-scope 範例 → false positive），verdict APPROVE。

### 上下級鏈影響
- 上級 ← 一般 Linux 桌面安裝／Flatpak 維運。
- 下級 → `toolkit-viz`／瀏覽器自動化任務（Chrome 就緒後才可執行）。

### 待辦／已知限制
- 未涵蓋 Chrome policy（企業政策 JSON）、`flatpak override` 細部權限與 Flatseal 操作的完整流程。
- 未測試 system scope 的完整安裝路徑（僅文件化指令與路徑差異）。
- 慢速替代方案（AUR `google-chrome`）未實測。
