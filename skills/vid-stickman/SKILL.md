---
name: vid-stickman
description: Use when 要把量子主題（或一般科普主題）製成 stickman 火柴人短片：A 模型引擎產分鏡與生成提示詞、B 程式碼引擎本地渲染成片。Triggers: 火柴人視頻、stickman video、量子科普短片、A/B 模式製片。
---

# Vid-Stickman — 量子主題火柴人短片（A/B 雙模式）

上游技能：`directing-stickman-videos`（kaomei，核心版）。本技能是其在本機量子主題上的實作沉澱：六個主題 × A/B 兩模式。

## 六個主題（來源：三目錄 04–09）

| # | 主題 | A 提示詞包 | B 旁白+分鏡 | B 成片 |
|---|---|---|---|---|
| 01 | 量子計算總覽 | `references/A-01-quantum-overview.md` | `references/B-01-quantum-overview.md` | `videos/01-quantum-overview-B.mp4` |
| 02 | 量子架構 | `references/A-02-quantum-architecture.md` | `references/B-02-quantum-architecture.md` | `videos/02-quantum-architecture-B.mp4` |
| 03 | 量子電路與調控 | `references/A-03-quantum-circuits.md` | `references/B-03-quantum-circuits.md` | `videos/03-quantum-circuits-B.mp4` |
| 04 | 量子資訊與讀出 | `references/A-04-quantum-readout.md` | `references/B-04-quantum-readout.md` | `videos/04-quantum-readout-B.mp4` |
| 05 | 量子晶片與製程 | `references/A-05-quantum-chips.md` | `references/B-05-quantum-chips.md` | `videos/05-quantum-chips-B.mp4` |
| 06 | 量測與儀控 | `references/A-06-measurement.md` | `references/B-06-measurement.md` | `videos/06-measurement-B.mp4` |

## 模式定義

- **A · 模型引擎**：交付分鏡＋逐鏡獨立提示詞（上游定義的完整停點）；實際生成需外部模型/API 授權與額度，不在此自動執行。
- **B · 程式碼引擎（本地 best-effort）**：`scripts/render_stickman.py` 以 PIL 火柴人（B1 風格要點：細線比例、雙髮束、橢圓眼、手勢動作）＋ffmpeg 渲染 1280×720、每片 12.5 秒、靜音字幕版。**揭露**：未含 TTS 旁白與上游音效資產，非 Ryan V4 等效成片；B references 附旁白腳本供後續配音。

## 製作流程

1. 從主題目錄取材定 5 鏡（標題/副標/道具板/一句旁白）。
2. A：依 `A-*.md` 模板產提示詞包，交生成模型逐鏡產片後剪輯。
3. B：改 `scripts/render_stickman.py` 的 shots 資料 → `render()` → ffprobe 驗證時長/大小。
4. 驗收：抽幀目視（文字可讀、火柴人完整、字幕未溢出）。

## 已知限制

- 上游 B 完整管線（TTS 供應商、字體授權、音效資產）未在本機配置；需高品質成片時依上游 `directing-stickman-videos` 的 B 工作流補齊。
- **旁白缺口（與 yt-vid 規則對齊，2026-12-10 檢視）**：現行 6 支 B 成片為靜音字幕版，未含旁白。本機已核實的旁白標準為 edge-tts `zh-TW-HsiaoChenNeural`（見 `yt-vid` 鐵律第 6 條，espeak 永久禁用）；補旁白時以 B references 的「旁白腳本」用 edge-tts 合成混音後重新渲染，勿以靜音版直接上傳公開頻道。
- **上傳狀態（2026-12-10 檢視）**：6 支成片尚未上傳 YouTube（頻道 uploads 11 支無 stickman 標題）；上傳依新規則預設 `public`。
- **字幕狀態**：現行成片為燒錄字幕版（每鏡字幕），符合「發佈前必須上字幕」（`yt-vid` 鐵律第 7 條，2026-12-10）之形式要求；補旁白版須以 edge-tts 實際時長重打時間軸後再上傳。
- 中文字體用系統 `uming.ttc`；手機尺寸可讀性未經真機驗證。

## Version Log

- 1.0.0 (2026-12-09)：初版。量子六主題（04–09）A 提示詞包 ×6＋B 本地渲染 MP4 ×6（各 12.5s）。
