# 自行開發技能清單（可攜）

> 本檔由本 repo 的**可攜掛載清單** `self-developed.list` 與各技能 `SKILL.md` frontmatter 產生。
> 清單母本是 `~/.config/skill-timer/self-developed.list`（由 `skill-timer` 擁有）；本 repo 同名同序，是同**一份**名單的跨主機鏡像。
> 治理規則（存放、掛載、變更、push gate）見 [SSOT.md](./SSOT.md)。
> 其它 host clone 本 repo 後，執行 `bash bootstrap.sh` 即可掛載所有技能。

## 使用方式（其它 host）

```bash
git clone git@github.com:phycomp/oskill.git ~/oskill
cd ~/oskill && bash bootstrap.sh
```

`bootstrap.sh` 在 `$HOME/.agents/skills`、`$HOME/.opencode/skills`、`$HOME/.claude/skills`
建立指向 `$HOME/oskill/skills/<name>` 的 symlink（幂等，已存在的真實目錄不覆蓋）。

## 清單（83）

| # | 技能 ID | 版本 | 用途 |
|---|---|---|---|
| 1 | `thesis-evolve` | (none) | Use when 使用者提到「論文」或「草稿」，要以中英文雙版本撰寫或修改科學論文／學位論文、分析草稿內容、寫作論文，需要去除 AI 味、讓內容順暢自然，或不確定何時該用 nature-writing、natural-w |
| 2 | `assign-maus` | (none) | Use when deploying or assigning work through OpenMausBot MCP: creating role-based bots, grouping them into a c |
| 3 | `assign-mcp` | (none) | Use when assigning work to agents via OpenMausBot MCP — creating role-based bots, grouping them into channels, |
| 4 | `audit-skill` | (none) | MANDATORY security gate for ANY agent skill work — develop, find, install, update, or re-review. Must be appli |
| 5 | `dev-skill` | 1.0.1 | 技能開發編排 SOP：從零建立新技能並同時建立 parent-child 鏈、同步 allow-list／交叉索引／changelog 的一條龍流程。 Use when 要把一個開發工作流（如「skill-family  |
| 6 | `distill-router` | 1.0.0 | 蒸餾／沉澱家族 parent / 單一入口：依目標把 request route 到既有 *-distill 與蒸餾沉澱技能（file-distill 目錄主題沉澱、topic-distill 主題蒸餾 pipeline |
| 7 | `mindmap-viz` | (none) | Use when the user wants to visualize a skill hierarchy / knowledge into an SVG mindmap, or run the demo drawin |
| 8 | `paperclip-launch` | (none) | Install, start, and auto-start Paperclip on this machine. Use when asked to install Paperclip, launch it, keep |
| 9 | `paperclip-router` | 1.0.0 | 公司營運與市場家族 parent / 單一入口：依目標把 request route 到既有 paperclip-*（Paperclip 公司/agent 平台治理、任務派送、部署、啟動）與 market-*/marke |
| 10 | `publish-to-github` | (none) | Publish a local folder (skill, script, or project) to GitHub: initialize git, commit, create a public/private  |
| 11 | `push-env-profile` | (none) | Use when 盤點本機工具/環境/個人設定後要製作成「可攜 OpenCode 環境剖面 kit」、要讓每台 session 自動載入剖面（auto-load profile）、要把剖面可攜到其它主機（environm |
| 12 | `push-repo` | (none) | Use when the user wants a directory turned into its own git repository and pushed to a remote — 「把這個資料夾獨立成一個 r |
| 13 | `push-router` | 1.3.0 | 推送／Git 家族 parent / 單一入口：依目標把 request route 到既有 push-*/\*-push/git-* child skill（通用目錄推 repo、Streamlit 部署、環境剖面上傳 |
| 14 | `push-hf` | (none) | Use when deploying to Hugging Face Spaces — hf CLI setup, Space creation/upload, build troubleshooting, and li |
| 15 | `push-kaggle` | (none) | Use when publishing datasets or notebooks to Kaggle — dataset creation/versioning, notebook push, credentials  |
| 16 | `push-streamlit` | 1.3.0 | Streamlit 網站推送技能：從本地開發 → GitHub 推送 → Streamlit Cloud / Hugging Face Spaces 部署，並可把主題文檔發布成 Kaggle Dataset；含 cred |
| 17 | `quant-channel` | 1.0.0 | 量化／金融頻道經營的 quant 特化 child skill：內容支柱、12 週選題日曆、SEO 標題與標籤、量化頻道 KPI 與差異化定位。Use when the user asks for quant/finan |
| 18 | `quant-router` | 1.1.0 | 量化／投資家族 parent / 單一入口：依目標把 request route 到既有 quant/stock/crypto/valuation child skill（量化交易與頻道、風險回測、量化視覺化、股票分析、 |
| 19 | `quantdinger-atlascloud` | (none) | Use when deploying or using QuantDinger for quantitative trading and the user wants Atlas Cloud as the LLM/AI  |
| 20 | `quantum-router` | 1.2.0 | 量子家族 parent / 單一入口：依目標把 request route 到既有 quantum-* child skill（QKD/PQC/ECC、qubit 架構/閘/視覺化、quantum ML、拓撲材料、低溫傳 |
| 21 | `quantum-llm` | 1.1.0 | LLM 驅動量子／電磁計算的 parent skill：當使用者要把 LLM 用於量子模擬、電磁模擬、Meep/FDTD 腳本生成、阻抗／熱負載／傳輸線計算時，載入本 skill 並 hook `em-llm` 執行；自 |
| 22 | `llm-router` | 1.0.1 | LLM 家族 parent / 單一入口：依目標把 request route 到既有 LLM 相關 child skill（本機 LLM backend、雲端免費 LLM API 資源、LLM 驅動電磁／量子計算、ag |
| 23 | `em-llm` | 1.1.0 | Use when the user wants to run local LLM-driven electromagnetic simulation, computation, Meep/FDTD script gene |
| 24 | `env-profile-ops` | (none) | Use when setting up or updating the OpenCode environment profile kit (env-profile): clone, install, generate p |
| 25 | `envprof-evolve` | 1.5.0 | 將 env-profile 管線與個人技能鏈的「開發→檢視→從對話沉澱→優化」流程沉澱為可重用 SOP。use when 要優化個人技能流程、延續 env-profile 重構、跑 audit/darwin/push g |
| 26 | `evolv-router` | (none) | DEPRECATED thin alias（2026-12-09 混合架構併入 envprof-evolve）。 Use when 舊觸發詞「evolv-router」「技能進化閉環」命中時轉介至進化泳道入口。 |
| 27 | `refactor-skill` | (none) | Use when reviewing and refactoring a collection of skills into a non-redundant, modular hierarchy with parent- |
| 28 | `rmbkgrnd-windows` | 1.1.0 | Use when 要清掉 Windows 11 的背景常駐程式、開機自動啟動項、吃掉記憶體的常駐服務， 或反過來要還原這些變更：使用者說「背景程式太多」「開機一堆東西自己跳出來」「記憶體快滿了」 「LINE/Teams/ |
| 29 | `repo-pull` | (none) | Use when cloning or updating a Git repository locally, especially environment-profile repos. Triggers on "git  |
| 30 | `rev-skill` | (none) | Alias for audit-skill plus skill rename and top-to-bottom logic consistency checking. Use when the user asks t |
| 31 | `sci-router` | (none) | Use when a scientific/physical topic must be routed across its lifecycle — local files + arXiv → references/pa |
| 32 | `chain-skill` | (none) | DEPRECATED thin alias（2026-12-09 精煉併入治理四站鏈）。 Use when 舊觸發詞「chain-skill」「refactor skills」「技能鏈重構」命中時轉介。 |
| 33 | `skill-crud` | (none) | DEPRECATED thin alias（2026-12-09 精煉併入治理四站鏈）。 Use when 舊觸發詞「skill CRUD」「技能生命週期」命中時轉介，不要在本技能實作。 |
| 34 | `skill-family` | 1.3.3 | Closed-loop skill family router / unified entry point to all self-developed skills (absorbed from skill-router |
| 35 | `skill-gvnor` | (none) | Use when 要建立、審查、稽核、修正、改名、退役或選用 agent skill，且意圖橫跨兩個以上技能治理技能（impl-skill / rev-skill / audit-skill / inspec-skill |
| 36 | `skill-router` | (none) | DEPRECATED thin alias → skill-family（索引/入口）+ push-router（同步）。 Use when 舊觸發詞命中「skill router」「list my skills」「sy |
| 37 | `search-repo` | (none) | Use when searching a GitHub repository for files, code, or content matching a keyword. Triggers on "search rep |
| 38 | `skill-timer` | (none) | Schedule a weekly Sunday-22:00 systemd user timer that runs the self-developed skill logic-compliance chain an |
| 39 | `social-router` | (none) | Use when the user wants social content handled as a closed loop — plan a post, produce copy and assets, publis |
| 40 | `toolkit-viz` | (none) | 統一展示所有蒸餾成果（Streamlit 網站／靜態 HTML／Markdown 索引），含技能盤點與主題儀表板，是本地/Cloud/Pages 部署的展示平台，並確保科研寫作成果在演示工具上以正確數學符號呈現。Use  |
| 41 | `topic-distill` | 1.3.1 | 主題蒸餾通用 pipeline：特定主題 → 本機找出所有檔案（PDF/MD、md5 去重）→ 分析主題成 subtopics → 蒸餾整合成 md 檔案（含來源註記）→ 逐 subtopic 網路搜尋充實 → 沉澱成技 |
| 42 | `topic-router` | 1.0.0 | Use when the user asks about topic distillation/visualization/topic-post, Obsidian note linking/markdown/PARA  |
| 43 | `txt-router` | 1.1.0 | 文件轉換家族 parent / 單一入口：依目標把 request route 到 txt 家族 child skill（純文字→Markdown→PPTX、Markdown→Word、既有 PPTX 編輯/操作，以及由 |
| 44 | `viz-router` | (none) | Use when visualizing skill hierarchies or generating a mindmap of local skills. Triggers on "mindmap", "skill  |
| 45 | `viz-dboard` | 1.0.0 | DEPRECATED - 舊名，請改用 viz-router（viz 家族父節點）。 |
| 46 | `vid-router` | 1.0.0 | 影片家族 parent / 單一入口：依目標把 request route 到既有 vid-xxx／xxx-vid／video-* 家族技能、video-autopilot 全流程、remotion-* 製作技能（以及  |
| 47 | `sssn-router` | 1.0.0 | OpenCode session（對話）家族 parent / 單一入口：依目標把 request route 到既有 sssn-* child skill（列舉 session、匯出 Markdown、跨 sessio |
| 48 | `sssn-watch` | 1.0.0 | 監看 OpenCode session DB 的新增/更新對話與關鍵字命中：以唯讀輪詢（poll）偵測自上次 watermark 後的新 session 或新訊息，輸出變更報告。適合排程/自動化（cron/every）或 |
| 49 | `file-distill` | (none) | Use when the user asks to 提炼, 蒸馏, distill, condense, refine, or extract reusable knowledge from a local docume |
| 50 | `qbit-gate` | (none) | Build correct 1/2/3-qubit logic gate selectors and circuits in Qiskit + Aer Streamlit demos. Use when a quantu |
| 51 | `qbit-viz` | (none) | Use when the user asks about quantum gates, Bloch sphere visualization, qubit state evolution, or Qiskit/Aer s |
| 52 | `quant-algo-auto` | (none) | Quantitative investing, algorithmic trading, and automation. Covers channel operations (content planning, scri |
| 53 | `quant-risk-bt` | (none) | Quantitative trading risk and backtesting skill — strategy development checklist, risk management rules (Kelly |
| 54 | `yt-vid` | (none) | Use when the user asks about video production, video scripts, storyboards, shot lists, YouTube SEO, content pl |
| 55 | `deploy-rakazo` | (none) | Use when deploying Rakazo (persistent AI teammates platform) on Railway with the one-click template, or when t |
| 56 | `inspect-skill` | (none) | Deprecated alias for chain-skill. Use only when the user explicitly says "inspect-skill" (backward compatibili |
| 57 | `boot-strap` | 1.0.0 | Use when 要在主機上掛載技能集合 repo(如 phycomp/oskill)或排查技能沒出現:clone／更新 repo、執行 bootstrap.sh 建立 symlink、用 --check 與 check |
| 58 | `pacman-upgrade` | (none) | Use when an Arch Linux `pacman -Syu` upgrade cannot be prepared or completed on this machine: dependency break |
| 59 | `bkup-archive` | (none) | Use when 要備份或還原家目錄到 Google Drive、安裝或調整每月備份排程、排查備份失敗（gws 認證或 keyring 錯誤、403 accessNotConfigured、雲端配額不足、postgres |
| 60 | `touch-pad` | 1.0.0 | Use when configuring or troubleshooting a laptop touchpad on Linux: enabling tap-to-click (輕觸點擊), natural scro |
| 61 | `yi-ching` | 1.0.0 | Use when 要查閱或延伸易經／易理知識:卦象結構(錯卦、綜卦、互卦、先後天方位)、周易經文與十翼義理、占卜方法(大衍揲蓍、六爻納甲、梅花易數)、納音五行與四柱八字,或來源 repo(YiChing／yijing)的 |
| 62 | `metaskill-evolve-review` | 1.0.0 | Use when 要檢視、盤點或沉澱 MetaSkill-Evolve（MES）的成果：框架技能保真度、 track-1 真實 skill 迭代數字、research/skillevolve-sg 原型與實驗、論文初稿狀 |
| 63 | `sculta-model` | 1.2.0 | 以 Sculta（純 Rust headless 3D 多面體建模引擎，原名 forma）進行本機 3D 建模： 用 Sculta-Pipe DSL 建出水密 3D 模型、strict 驗證不變式、產出 studio r |
| 64 | `assign-box` | 1.2.0 | Use when assigning coding / research / browser tasks to the Simular "box" — a cloud Linux desktop with Chrome  |
| 65 | `opencode-keybinds` | (none) | Use when editing, reviewing or debugging OpenCode TUI keyboard shortcuts in cli.json: a key combo does nothing |
| 66 | `chn-ime` | 1.3.2 | 在 Linux 安裝與除錯中文輸入法（fcitx5 框架 + Rime 自定義碼表輸入法）： 套件安裝、X11/Wayland 環境變數、自訂 schema 與字典、重新部署，以及 「Rime addon 靜默不載入」的 |
| 67 | `chrome-install` | (none) | Use when installing, reinstalling, repairing or verifying Google Chrome on Linux, especially as a Flatpak: `fl |
| 68 | `flatpak-install` | 1.0.0 | Use when installing, updating, repairing or removing a GUI app on Linux via Flatpak/Flathub (Zoom、Chrome、Spoti |
| 69 | `nvim-rc` | 1.0.0 | 在 Linux 維護 Neovim 設定（~/.config/nvim/init.vim）啟動健康： 棄用 API 警告（vim.tbl_flatten）、python3 provider 遺失（E319）、 py3fi |
| 70 | `gnome-term` | (none) | Use when configuring or troubleshooting GNOME Terminal (gnome-terminal) on Linux: changing the font or font si |
| 71 | `arch-chrome` | 1.2.0 | Use when a Chrome-family browser is installed but 「chrome 無法啟動」、terminal 打 `chrome` 說 command not found、桌面圖示點了 |
| 72 | `line-config` | (none) | Use when setting up or configuring LINE (the messaging app, jp.naver.line.android) on Linux through Waydroid/A |
| 73 | `innobiz-market` | 1.4.0 | 蒸餾「創新商業模式與行銷渠道」主題：AI 寫作/內容工具定價分層、社群自動化發布通路（Meta Graph API/RPA/排程工具）、AI Agent 產品化與 AaaS 變現、企業/B2B/B2G 合作與第三方背書通 |
| 74 | `pay-setup` | 1.0.0 | Use when 要設定、驗證或除錯 Stripe 金流:取得 sk_test/sk_live Secret key、安全寫入 .env(隱藏輸入、600、gitignore)、建立 Checkout Session、w |
| 75 | `icewm-mngr` | 1.2.0 | Use when configuring or troubleshooting IceWM on Linux: editing the toolbar (adding an app like google-chrome) |
| 76 | `innobiz-quantum` | 1.1.0 | 蒸餾「創新量子、演算法、物理的商業模式」主題：量子軟體/QCaaS 定價（per-shot/分鐘/保留時段/月訂閱）、QAOA/VQE 演算法服務與古典基線閘門、量子次系統（Cryo-CMOS 讀取、柔性互連）與 Haa |
| 77 | `wifi-menu` | 1.3.0 | Use when configuring or switching wireless networks on this Arch Linux machine from wpa_supplicant-style `~/<n |
| 78 | `xorg-wayland` | (none) | Use when 本機要把顯示從 Xorg 切到 Wayland、或要確認顯卡/面板能用的最高解析度， 包含 xrandr/EDID 原生模式判定、Hyprland 0.57 Lua 設定、Weston 巢狀測試、 以及 |
| 79 | `vid-stickman` | (none) | Use when 要把量子主題（或一般科普主題）製成 stickman 火柴人短片：A 模型引擎產分鏡與生成提示詞、B 程式碼引擎本地渲染成片。Triggers: 火柴人視頻、stickman video、量子科普短片、 |
| 80 | `pay-integration` | (none) | Use when configuring multiple payment gateways (Stripe, LINE Pay, GreTai/ECPay) on this Arch Linux machine, es |
| 81 | `moli-browser` | 1.0.0 | 使用 Moli（lexmount Rust 無頭瀏覽器，`moli` 指令）做快速截圖與頁面自動化，並與 Chrome／Chromium 分工驗證：Moli 適合一般頁面抓取與截圖（快、省記憶體），涉及影片播放／字幕軌呈 |
| 82 | `scrn-shot` | (none) | Use when 需要在 Linux X11 桌面擷取螢幕畫面、截圖、抓視窗或區域畫面、複製圖片到剪貼簿、設定截圖快捷鍵（IceWM Alt+Shift+S），或排查截圖失敗（黑圖、空檔、抓錯視窗、熱鍵無反應）：scre |
| 83 | `muse-bridge` | (none) | Use when 要在 OpenCode 與 Muse Code（`muse` CLI）之間互相調用、設定 muse 使用 OpenCode provider、排查 muse 連線錯誤（401/400/429、Model |

---

*母本：`~/.config/skill-timer/self-developed.list`；本 repo 為同名同序鏡像；技能本體在 `skills/<name>/SKILL.md`。*
