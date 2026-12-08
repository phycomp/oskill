# 2026-12-09 — push-repo 沉澱：非互動排程推送的憑證機制（常駐 askpass）

背景：鐵律新增「晚上 22:00 自動 push-repo」（systemd user timer）。首次試跑時 commit 成功、push 失敗於非互動環境無憑證（`could not read Username for 'https://github.com'`）。使用者指示至 `~/bkupUleam` 找尋 ask_pass，本次將尋找程序與建置方式沉澱入 `push-repo` 技能。

## 備份尋找（結果：無現成 askpass 腳本，改找憑證本體）

1. 鬆散檔 `find` 無獲；69 個封存檔（合計含 `三目錄.tar.gz` 859 成員）以 `tarfile` 掃成員名（>1GB 者跳過並註明）：唯一 askpass 命中是 yay 原始碼快取裡的上游測試夾具 `ssh-askpass-fullscreen`，與使用者憑證無關。
2. 改掃憑證本體：在 `dotfiles.tar.gz` 找到 `~/.credentials`（94 bytes、單行、600）。遮罩分類確認為 fine-grained PAT 前綴家族（只輸出前綴家族與長度），再以 GitHub API 只驗證 login 與權限（`curl /user` 回 200、login=phycomp），全程不印出 token 值。
3. `軟體.tar.gz` 內的同名工具檔曾為符號連結指向他人家目錄路徑——引用備份檔時須追到真正檔案所在的封存（本次 `麥圖片III.py` 即為此例，nvim 場景）。

## 建置（常駐 askpass）

- 還原 `~/.credentials`（600）；新建 `~/.local/bin/git-askpass.sh`（Username 回 owner login、Password 回讀檔；腳本本身不含密文）。
- 夜間排程腳本（`~/.local/bin/oskill-nightly-push.sh`）匯出 `GIT_ASKPASS` 並設 `GIT_TERMINAL_PROMPT=0`（憑證失敗即快速中止記錄，不掛住等待輸入）。
- 試推驗證：16 個領先 commit 全數推送成功，遠端 HEAD 與本機一致；掃描時在暫存區留下的憑證副本已刪除，只留正式位置一份。

## 沉澱內容（push-repo 技能）

- SKILL.md 憑證節新增 **2b. 非互動／排程推送：常駐 askpass**（與既有一次性暫存 script 並列為同一原理的兩種存活期；含公開 repo fetch 免登入會遮蔽 push 憑證問題的注意事項）；
- 失敗表新增 `could not read Username` 一列；
- 「存放」項下新增憑證遺失時的備份尋找程序（封存掃描法、遮罩分類、只驗 login、還原 600、清暫存副本）；
- `references/troubleshooting.md` 憑證節補排程推送段落；
- 補上先前缺失的 frontmatter `allowed-tools` 宣告。

## 驗證與治理

- 既有測試 30/30 全過（pytest 未安裝，以等價手動執行器執行；其產生的 `__pycache__` 已清除）。
- 稽核：基線 061011 共 16 findings；補宣告後最終 061238 共 15 findings（LP3 消除、本輪新增文字無新 findings），全數判定為誤報／文件範例／安全 argv 模式，verdict CAUTION 接受，drift 13/13 OK。
- `check-governance.sh` GOVERNANCE_OK failures=0。
