---
name: yt-vid
description: >
  Use when the user asks about video production, video scripts, storyboards,
  shot lists, YouTube SEO, content planning, publishing workflow, or applying
  the closed-loop skill method to video work. Not for quant strategy (quant-algo-auto).
---

# YouTube Video Production

End-to-end video production skill for YouTube content — from content planning through script writing, storyboard, shot list, batch shooting, SEO, and publishing.

## When to Use

- Planning video content (topics, calendar, pillars)
- Writing video scripts (two-column AV, hooks, CTAs)
- Creating storyboards and shot lists
- Batch shooting / filming plans
- YouTube SEO (title, tags, description, thumbnail)
- Production workflow (weekly schedule)
- Publishing checklist

## Core Principle

**Videos are won in pre-production.** The cheapest edit is on paper. A words-only script plans half the video; the visual half gets improvised. Write what's seen, beat by beat.

## Skill maintenance loop — 引用 `chain-skill`

This skill follows the closed loop owned by `chain-skill`. **Do not duplicate its rules here** — load `chain-skill` when changing this skill:

`usage scenario → strict logic → doc compliance → code compliance → need-based hook → distill`

Closing the loop means writing the correction into this SKILL.md, re-running
audit + drift verify, and recording the date in `Logic check:`. Reporting a
problem without writing it back is an open loop.

> **唯一來源宣告：** `~/.config/skill-timer/self-developed.list`（由 `skill-timer` 擁有）是「哪些 skill 算自行開發」的 single source of truth。本 skill 的各種表僅供索引，不是判定依據。

## Need-based hooks — 需要時才 hook

Hook by **workflow goal**, not by skill name. Do not invoke every video skill on every task.

| Goal | Hook | Skip when |
|---|---|---|
| Write script / storyboard / shot list | `scripting-and-storyboarding` (SCENE framework) | Already have an approved AV script |
| Add transitions / effects in edit | `ffmpeg-transitions-effects` | Simple cut suffices |
| Post-publish performance analysis | `youtube-analytics` | Before publishing |
| Plan topics / SEO / publishing checklist | none — this skill owns it | — |
| Publish updated skill to repo | `skill-router` (sync rule), `audit-skill` (gate) | No local changes |

A hook without a matching goal is a violation — it adds cost and blurs ownership.

## Doc + code compliance — 文件層與程式層

A checklist tick is not evidence. Verify both layers before publishing:

| Layer | Check | Failure example (RED baseline) |
|---|---|---|
| Doc | Script, storyboard, and shot list match the actual edited video | Shot list written but video improvised on camera |
| Code | Quant videos: code runs from the linked GitHub repo and numbers in the video reproduce | Checklist says "reproducible" but repo has no notebook |

If code contradicts the script, fix the code or rescript — never paper over it
with a `legacy` label or an unchecked assumption.

## Content Pillars

Define 3-4 content pillars for your channel. Example for a finance/quant channel:

| Pillar | Focus | Example Topics |
|--------|-------|----------------|
| **Backtesting & Validation** | Walk-forward, overfitting, Monte Carlo | "How to avoid overfitting" |
| **Strategy Implementation** | Code walkthroughs, tutorials | "Backtest a dual MA in 10 min" |
| **Risk & Position Sizing** | Kelly, drawdown, correlation | "Kelly Criterion: formula to code" |
| **Market Microstructure** | Slippage, fees, factors | "How slippage eats your alpha" |

## 10-Minute Video Template

```
0:00-0:30  Hook (problem/pain point, specific number)
0:30-1:30  Concept (1 core idea)
1:30-6:00  Code demo (screen recording, step-by-step)
6:00-8:00  Results + common pitfalls
8:00-9:00  Summary + next week preview
9:00-10:00 CTA (subscribe/comment/download code)
```

## Two-Column AV Script

Every script has two columns: **Audio** (what's said) and **Visual** (what's shown).

| Audio (VO/SFX) | Visual (Action/Shot) |
|----------------|----------------------|
| [VO] Hook line | Title card + B-roll |
| [VO] Concept explanation | Diagram animation |
| [VO] Code walkthrough | Screen recording |
| [SFX] Sound effect | Transition |
| [Action] Cut to camera | Talking head |

Rules:
- If the visual isn't written, it will be improvised
- No "me talking" twice in a row — plan visual variety
- Runtime math: ~130-150 wpm → 300 words ≈ 2 min video

## Storyboard (Decision Document, Not Art)

The storyboard answers one question: **"What's on screen at this beat?"**

Forms (cheapest first):
1. **Shot table** — beat, visual, duration, notes
2. **Stick figures** — rough sketches
3. **AI previz frames** — character-consistent boards (2026: 12 frames in 40-60 min)

Skip boards where a shot list suffices. For AI video, each panel = the shot brief.

## Shot List & Batch Shooting

Number every shot. Then **regroup by setup** (location/framing/outfit), not by video order. This enables batch shooting — two weeks of content in one afternoon.

Label footage: `vid#-shot#` for easy identification.

## SEO & Publishing

### Title Formula
`[Concept] + [Tool] + [Promise/Result]`
- "Walk-Forward Optimization: Validate your strategy with Python"
- "Kelly Criterion in algorithmic trading: from formula to code"

### Tags (5-8 per video)
Mix broad + specific: `quantitative trading`, `algorithmic trading`, `Python`, `backtesting`, `vectorbt`

### Description (200+ words)
- Keyword in first 2 lines
- Links, timestamps, chapters
- Call to action

### Thumbnail
- 1280x720, high contrast
- Face + text + emotion
- Test at small size

## Production Workflow (Weekly)

| Day | Task |
|-----|------|
| Mon | Topic selection + script outline + code |
| Tue | Record code demo + narration |
| Wed | Edit + subtitles + thumbnail |
| Thu | Review + schedule (publish Fri 18:00) |
| Fri | Publish + community engagement |

## Publishing Checklist

- [ ] Script written (Hook → Concept → Code → Results → CTA)
- [ ] Code tested and reproducible
- [ ] GitHub repo updated with code + notebook
- [ ] Thumbnail designed (1280x720)
- [ ] Title < 70 chars with keyword
- [ ] Description 200+ words
- [ ] Tags 5-8
- [ ] **Subtitles added & verified（發佈前強制）**：zh-TW 字幕軌或燒錄字幕，與旁白同步；未完成不得發佈（見 Guardrails 7）
- [ ] Privacy set to **public** on upload（直接公開；2026-12-09 規則，先前 unlisted 預設廢止）
- [ ] Scheduled for Friday 18:00
- [ ] Community post / teaser prepared

## KPIs (review every 4 weeks)

| Metric | Target |
|--------|--------|
| CTR (click-through rate) | > 5% |
| AVD (average view duration) | > 50% (10 min → 5+ min) |
| Subscribe conversion | > 2% |
| Comment rate | > 1% |

## Differentiation

- **Research hygiene**: emphasize "how to validate" not "what to buy"
- **Reproducible code**: every video links to GitHub repo
- **Honest results**: show real slippage/fees/overfitting
- **Chinese market**: first-mover advantage in niche topics

## Guardrails

1. Never present backtested returns as guaranteed future performance.
2. Always disclose limitations (overfitting, survivorship bias, look-ahead).
3. Never recommend specific stocks/securities as investment advice.
4. Always include risk disclaimers in video content.
5. Paper trade before live trading; start small.
6. **旁白採用 edge-tts 人聲、禁用 espeak（永久規則，2026-12-09）**：影片旁白一律使用 edge-tts（預設聲線 **`zh-TW-HsiaoChenNeural`**、預設語速）；**禁止以 espeak／espeak-ng 合成旁白**，不得以「快速測試」為由混入正式成品。例外僅限完全不公開的內部短測，且不得上傳。聲線依據：2026-12-09 核實既往分佈影片「量子金鑰分發 (QKD) — BB84 …」（`KOtXYekCow0`）——(1) 原始檔直接證據：備份解壓目錄 `~/bkupUleam/home-backup-20261204-160704/影音/ytauto/scripts/make_short_voice.py`（2026-12-10 由 `影音.tar.gz` 解壓整合，tarball 已刪）（及 transitions/sub 變體）以 `edge_tts.Communicate(text, voice)` 合成、預設 `--voice zh-TW-HsiaoChenNeural`，且 `output/qkd_hf_complete/upload_result.json` 的 videoId 即 `KOtXYekCow0`、content/metadata 無 voice 覆寫；(2) 聲學複核：首句基頻 213.3 Hz、時長 7.20s 與 HsiaoChen 合成（213.3 Hz、7.32s）一致，MFCC-DTW 0.506 遠低於 HsiaoYu 1.505／Xiaoxiao 1.752／espeak 2.639（F0 90.9 Hz）。
7. **發佈前必須上字幕（永久規則，2026-12-10）**：經 yt-vid 發佈到 YouTube 的影片，公開前必須完成中文字幕並驗證與旁白同步——以 zh-TW 字幕軌（SRT 上傳）或燒錄字幕擇一，**未上字幕不得發佈、不得先公開後補**。字幕時間軸須以 edge-tts 旁白的實際時長／詞界或核對後轉錄產生，不得憑估計誤植。例外僅限完全不公開的內部短測。
8. Never tick a publishing item without verifying the artifact (doc + code compliance).
9. Never hook a video skill without a matching workflow goal.

## References

- `chain-skill` — owns the closed loop; load it when changing this skill (do not duplicate)
- `skill-router` — owns the sync rule when updated skills must be pushed to a repo
- `audit-skill` — security gate before publish/install
- `scripting-and-storyboarding` skill — SCENE framework for pre-production
- `ffmpeg-transitions-effects` skill — FFmpeg transition recipes
- `youtube-analytics` skill — YouTube Data API analytics
- `social-media-skills/skills@scripting-and-storyboarding` — scripting + storyboarding
- Logic check: 2026-11-23 — strengthened with the closed-loop rule by reference (user request: 「引用閉環規則 開發視頻製作技能」). Added `Skill maintenance loop` (hooks `chain-skill`, does not duplicate it), `Need-based hooks` goal table, `Doc + code compliance` table, allow-list single-source declaration, and guardrails 6–7. RED evidence reused from prior observations (stale doc vs reality, raw source misused, unnecessary hooks, doc-only fix). Name kept as `yt-vid`; no duplicate video skill created.
