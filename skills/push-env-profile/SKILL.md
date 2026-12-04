---
name: push-env-profile
description: Use when 盤點本機工具/環境/個人設定後要製作成「可攜 OpenCode 環境剖面 kit」、要讓每台 session 自動載入剖面（auto-load profile）、要把剖面可攜到其它主機（environment profile kit / portable profile）、或要上傳環境剖面到 repo 時。與 push-repo 不同：push-repo 是通用任意目錄推 repo，本 skill 是環境剖面 kit 的領域流程。症狀：剖面含版本號/絕對路徑/憑證值、clone 後檔案消失無從對帳、remote/owner/可見性未裁決就想 push。 推送環境剖面
---

# Push Env Profile

## Overview

把「盤點 → 可攜剖面 kit → 自動掛載 → 上傳 repo」沉澱成可重用流程。**核心原則：遠端/不可逆寫入需要裁決；本機可逆工作先做完。gate 正好落在不可逆那一點。**

主體是交付 gate checklist：每項 REQUIRED，且須寫出 Done 判據。這不是禁止清單——時間壓力下 agent 本就會拒絕捷徑，落差其實是結構性遺漏。

## When to Use

- 要盤點本機工具/環境/個人設定並做成可攜剖面
- 要讓 OpenCode 每台 session 自動載入剖面（canary 驗證）
- 要把剖面 kit 上傳 repo 並在其它主機重現
- 症狀：剖面含版本號、絕對路徑、憑證值；clone 後檔案消失無從對帳；remote/owner/可見性未裁決就想 push

不用於：單純推任意目錄（用 push-repo）。

## 交付 gate checklist（每項 REQUIRED，附 Done 判據）

**G1 盤點。** 必填欄位：OS/kernel（`/etc/os-release` + `uname`）、套件管理器與套件數、工具版本（`command -v` + `--version`，缺席跳過）、shell/別名/PATH、編輯器/輸入法、skill 目錄、語系/時區、git 身份（**以 phycomp 為推送帳號，email 依各機設定**；未確認前用 placeholder `<PHYCOMP_GIT_EMAIL>`，不猜）。憑證只記「路徑存在：是/否」，絕不抄值。
Done：上述欄位齊全；剖面內 `grep` 不到任何 token/API key/私鑰值。

**G2 兩層分離。** repo 只放產生器 + `profile/portable.md`（慣例/模式，無版本號、無絕對路徑、無值）+ credential 模板 + install/bootstrap。每台機器本機重新生成 `~/.config/opencode/environment-profile.md`；**本機 snapshot 絕不分機 commit 進 repo**。
Done：`git ls-files` 無本機 `environment-profile.md`；portable.md 無版本號/絕對路徑。

**G3 可移植性。** `command -v` 守衛、`unknown`/缺席後備、`pacman|apt|dnf|brew` 偵測、`HOME` 用 `${HOME:?HOME must be set}`（**禁止 `${HOME:-/home/sam}` 硬編碼**）、WSL 路徑當概念不寫死使用者名。
Done：`bash -n` + 缺席工具的機器實跑不報錯；`grep -n '/home/'` 無硬編碼使用者路徑。

**G4 掛載。** `opencode.jsonc` 的 `instructions` 陣列加剖面路徑，幂等（已存在不加），改前備份 `.bak.<timestamp>`。canary（time + sha）寫入剖面，開新 session 背 canary 驗證真的自動載入。
Done：新 session 能背出 canary；重跑 install 不產生重複條目；備份檔存在。新 session 不可得 → 停在 G4 回報缺口；「canary 已備妥」不算 Done。

**G5 推送。** **REQUIRED SUB-SKILL:** Use `push-repo`，照它 Phase 1–7 走，不可自創等價驗證法（自創法會漏掉「clone 後消失的檔案去哪了」，而這是 clone 的人看不到的資訊）。`preflight.py`／`verify_push.py` 在可讀範圍內不可取得 → 停在 G5 前回報缺哪支腳本，請使用者提供路徑或授權；**不可自創等價腳本，自創腳本的 fail=0 不算 Done 證據**。必備：
- Phase 1 `preflight.py` 讀 preflight.md（機密工作區+歷史、大檔、巢狀 repo 三節）。
- `.gitignore` + `_repo_excluded.tsv` 四欄 `path/size/reason/backup`，每列都要有 reason 與 backup（本機唯一寫「本機唯一，勿刪」）。
- 對帳等式 `disk = tracked + excluded`，沒有第三類。
- remote URL 不含 token；憑證只用 `gh auth setup-git` 或暫存 `GIT_ASKPASS`（真實檔案 `mktemp` + `chmod 700` + `trap rm`；**禁用 process substitution**，`GIT_ASKPASS=<(printf ...)` 是不可 exec 的 pipe，git 回 exit 128）。
- 建立 repo：`gh repo create ... --private` 或 API `POST /user/repos`；API 需 `Administration:R/W` + All repositories，不足就停下請使用者手動建，不反覆試、不改 public、不 force push。
- 推送帳號 phycomp；owner/visibility 依裁決（見 Stopping predicate）；remote 用 `https://github.com/phycomp/env-profile.git`。
- Phase 6 `verify_push.py` fresh clone 逐檔 md5、`git fsck`、對帳、clone 無機密，**fail=0 才算完成**；`git ls-files -s | grep 160000` 要空。
Done：verify fail=0；交付摘要含 tracked/disk/excluded 三數字、remote URL、verify fail=0、機密與大檔處置。

**G6 機密 hygiene。** **REQUIRED BACKGROUND:** `audit-credential` 做 publish readiness。repo 只放 sanitized 模板＋placeholder；`.gitignore` 擋 `*token*` / `*.env` / `credentials*.json` / `client_secret*.json` / `id_*` / `.ssh/` / history / 雜物。四重證明：regex/entropy 掃剖面+staged diff、staged-list∩credential-list=∅、fresh clone 重掃。已推出的憑證視為洩漏，先輪替再改歷史；`filter-branch` 前先 `cp -a` 備份。
Done：四重證明全綠，機密清單與 staged 交集為空。

## Stopping predicate（條件式，不是無條件「先問」）

- 使用者**已明確裁決** owner 與 visibility → 照裁決走（如 phycomp repo、private），不停。
- 使用者**未裁決** → 停在 push 前問；本機盤點/產生/掛載/對帳先做完。
- token 帳號 ≠ 目標 owner → 停在 push 前（除非已裁決用哪個帳號）。
- API 建 repo 權限不足 → 停下請手動建，不改 public、不 force push、不反覆試。

## Quick reference

Done 判據見各 gate；本表只回答「用哪支工具」。

| 交付 | REQUIRED 工具/產物 |
|---|---|
| 盤點 | `generate-profile.sh` |
| 掛載 | install.sh + canary（新 session 驗證） |
| 推送 | push-repo Phase 1–7（`preflight.py` / `verify_push.py`） |
| 對帳 | `_repo_excluded.tsv` + preflight/verify |
| 機密 | audit-credential（四重證明） |

## Common mistakes（G 段未覆蓋的環境坑）

- 假設 `gh` 已裝／SSH key 可用（本機兩者都壞）→ `command -v` 守衛 + `GIT_ASKPASS` 真實檔案。
- 初稿混入簡體字 → 全文繁體（environment-profile 硬規則）。

## Red Flags - STOP

- 未裁決 owner/visibility 就想 push
- 自創 md5/驗證法代替 `verify_push.py`，或拿自寫 preflight/verify 的 fail=0 冒充 Done
- 工具或新 session 不可得時不回報缺口，自行替代或宣稱完成
- 說「會用 push-repo」但沒照 Phase 1–7
- 剖面出現 `/home/sam`、版本號、憑證值，或本機 snapshot 被 commit

任一出現 → 回到交付 gate checklist 補齊 REQUIRED 項。
