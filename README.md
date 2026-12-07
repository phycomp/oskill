# oskill

A collection of self-developed agent skills.

## 單一更新鏈

本機 skill 更新只有 `~/oskill` 一個上游（SSOT）；`~/oskill-work` 自 2026-12-07 起視為 deprecated，僅供歷史追溯，不再更新。19 個舊 skill repo（含 `.git`）與三個 skill 目錄原檔已完整備份到 `~/skill-repos-archive/2026-11-30/`（含 tar 離機備份）。`~/.agents/skills`、`~/.opencode/skills`、`~/.claude/skills` 的 skill 項目皆為指向 `~/oskill/skills/<name>` 的 symlink；`~/.agents/skills/toolkit-viz` 是為了讓 Streamlit SSOT 可被 skill 搜尋找到而新增的必要入口。往後規則更新只在 `~/oskill` 進行，一次生效、處處一致。回滾步驟見 spec 第 7 節與備份 tar。

## Skills

### Social media suite

Root architecture and its 14 sub-skills. Start from `social-media-suite` — it maps every
sub-skill to a layer (content → publishing → video → push → analytics).

| Skill | Description |
| --- | --- |
| `skill-toolchain` | Unified entry point to all self-developed skills |
| `social-media-suite` | Root architecture: routes any social request to the right sub-skill across Facebook, Instagram, YouTube, TikTok, LinkedIn, Threads, X and LINE |
| `social` | Social content creation, scheduling, and social listening for LinkedIn, X, Instagram, TikTok and Facebook |
| `social-post` | Write FB/IG/YT/Threads/X copy from your own past posts and their performance; local workbench, publish-after-confirm, comment replies, outcome learning |
| `remotion-social` | Record platform flows with Playwright and compose them into Remotion video projects |
| `social-publish` | Publish posts, create groups and download albums on Xiaohongshu / Facebook / LINE / Instagram / TikTok |
| `social-publisher` | Multi-platform publishing automation: schedule, post and track across TikTok, Instagram, YouTube and LinkedIn |
| `fb-app-post` | Post to a Facebook Page via Graph API: app setup, Page Access Token, `pages_manage_posts` troubleshooting |
| `x-article-draft-uploader` | Upload local Markdown to X/Twitter Articles drafts, including Markdown pipe tables and 5:2 cover images |
| `youtube-studio-browser-upload` | Upload to YouTube Studio through browser automation, with UI-state verification and evidence-based stop rules |
| `youtube-oauth-upload` | Upload or schedule via the YouTube Data API with an OAuth desktop client, including consent and channel checks |
| `shorts-pipeline` | End-to-end Short-form pipeline: topic selection, production, acceptance, caption/upload packages, scheduling |
| `push-streamlit` | Push a Streamlit site to GitHub and deploy to Streamlit Cloud / Hugging Face Spaces / Kaggle |
| `push-repo` | Turn a directory into its own repo and push it: read-only preflight, exclusion ledger, post-push fresh-clone verification |
| `git-push` | Git push to GitHub: PAT scopes, remote setup, large-file and workflow-scope troubleshooting |
| `git-commit-and-push` | Split uncommitted changes into a few logical, single-concern commits, then push |

### Other

| Skill | Description |
| --- | --- |
| `paperclip-launch` | Install, start, and auto-start a local Paperclip instance, including health checks and startup repairs |
| `env-profile-ops` | Set up and maintain the OpenCode environment profile kit |
| `refactor-skill` | Refactor a skill collection into modular parent-child chains |
| `viz-dboard` | Visualize skill hierarchies as a mindmap SVG |
| `inspect-skill` | Review and refactor a set of skills into a modular parent-child hierarchy |
| `repo-pull` | Clone or update a Git repository locally, with optional install script execution |
| `assign-maus` | Deploy and assign work through OpenMausBot MCP: role-based bots, channels, kickoff messages, task assignment |
| `assign-mcp` | Assign work through OpenMausBot MCP: bot/channel discovery, task creation, kickoff, progress tracking, interruption |
| `assign-colab` | Connect to Google Colab, deploy an LLM runtime, expose it via tunnel, and assign inference tasks from another host |
| `deploy-rakazo` | Deploy Rakazo on Railway with the one-click template, or take over/reconnect/retrieve results from an existing deployment |
| `publish-to-github` | Publish a local folder or skill to GitHub end-to-end |
| `quant-algo-auto` | Quantitative investing, algorithmic trading, and automation skill |
| `audit-skill` | Security-first workflow for developing or installing agent skills |

## Install a skill

Copy the desired skill folder into your skills directory:

```bash
cp -r skills/paperclip-launch ~/.agents/skills/
```

Skills live under `~/.agents/skills/` or `~/.opencode/skills/` depending on which agent
runtime reads them; both layouts work, the folder content is the same.

### 本機自建技能（2026-11-27 彙入）

| Skill | 來源 |
| --- | --- |
| `inkling-mini` | `.agents/skills/inkling-mini` |
| `llm-router` | `.agents/skills/llm-router` |
| `physics-sympy` | `.agents/skills/physics-sympy` |
| `push-repo` | `.agents/skills/push-repo` |
| `push-router` | `.agents/skills/push-router` |
| `quantum-llm` | `.agents/skills/quantum-llm` |
| `em-llm` | `.agents/skills/em-llm` |
| `skillrule-viz` | `.opencode/skills/skillrule-viz` |
| `innobiz-market` | `.opencode/skills/innobiz-market` |
| `physim-topics` | `.opencode/skills/physim-topics` |
| `qc-skill` | `.opencode/skills/quantum-website` |
| `task-changelog` | `.opencode/skills/task-changelog` |
| `toolkit-viz` | `.opencode/skills/toolkit-viz` |

### Viz 家族（2026-11-27 deprecated 設定）

| Skill | 狀態 |
| --- | --- |
| `viz-router` | viz 家族 parent；由 viz-dboard 更名而來 |
| `viz-dboard` | DEPRECATED stub；`replaced_by: skills/viz-router/SKILL.md` |


## 可攜技能清單（其它 host 載入）

本 repo 是可攜掛載來源，目前掛載清單 56 項（`self-developed.list`，純技能名稱，無路徑／版本／憑證值）。**「哪些技能算自行開發」與「要掛哪些」是同一份名單**：母本在 `~/.config/skill-timer/self-developed.list`，本 repo 的同名檔案是同序鏡像；完整規則見 [SSOT.md](./SSOT.md)。`SKILLS.md` 是含用途的清單索引（列數＝掛載筆數）；`bootstrap.sh` 在其它 host 建立 symlink。

```bash
git clone git@github.com:phycomp/oskill.git ~/oskill
cd ~/oskill && bash bootstrap.sh          # 掛載全部清單項目
bash bootstrap.sh --check                  # 唯讀驗證，不寫入
bash scripts/check-governance.sh           # 清單／索引／symlink／憑證一次驗
```

技能本體在 `skills/<name>/SKILL.md`；既有 17 技能為 SSOT 保留，21 技能由 runtime 封裝補入（2026-12-04）。
