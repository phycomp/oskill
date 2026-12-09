---
name: bible-tao
description: Use when 使用者談聖經證道、聖經印證天道、美國神父證道、靈魂之門、聖靈與火施洗、真理聖靈/天命明師印證，或要檢視/展示聖經證道蒸餾成果與撰寫相關證道內容時。涵蓋以聖經經文印證大道、點道儀式、折紙演示（方舟/永生一點）的 7 個子主題蒸餾。所有回覆與產出文件使用繁體中文（正體中文）。
version: 1.1.0
---

# Bible-TAO — 聖經證道（聖經印證天道）

本技能由 `topic-distill` S5 路徑 A 沉澱自 `~/三目錄/14_宗教與修行/聖經證道_主題蒸餾/`（2026-12-09 蒸餾）。蒸餾檔全文在 `references/`，本檔只做路由與展示規則；定量/引文細節必須回讀 references 或本地來源原件。

## 快速路由

| 需求 | 讀這份 |
|------|--------|
| 主題地圖、來源映射、爭議總標註 | `references/00_主題總覽.md` |
| 逾越節、安息日（第七日→第一日、初熟節） | `references/01_逾越節與安息日.md` |
| 希伯來/以色列/猶大/猶太、撒馬利亞人 | `references/02_以色列民族與名詞.md` |
| 聖經結構、耶穌生平地理、神蹟清單 | `references/03_聖經內容與耶穌生平.md` |
| 尼西亞/553會議、宗教改革、神殿燈律令 | `references/04_基督教演化與神殿禮儀.md` |
| 耶和華=自有永有、真神=上帝、眼燈/玄關竅 | `references/05_道上帝與自性.md` |
| 真理聖靈、收割天使、素食/洗禮/龍天表印證 | `references/06_三期末劫與天命明師.md` |
| 1996美國神父折紙見證、靈魂之門影音版 | `references/07_美國神父證道見證.md` |

## 核心經文群

太3:11-12（聖靈與火、持簸箕/扇子）、太13:24-30（麥子與稗子）、約16:12-13（真理聖靈）、啟7:2-3（永生神印、額上印）、太7:13-14（窄門）、太25（十女童）、太6:22-23（眼=燈）。

## 爭議標註（引用時必須保留）

- 「553年刪除輪迴說」無主流教會史證據，標【爭議/傳統說法】（見 references/04）。
- 一元十二會（10800年）、1948無花果樹解經屬本地詮釋框架，非聖經原文（見 references/06）。
- 美國神父1996見證與「靈魂之門」影音版屬信仰見證文獻，無獨立史料佐證，標【未驗證：信仰見證】（見 references/07）。
- 伯利恆出生地考古未閉合；「考古證實」與「聖經記載」須分開陳述（見 references/03）。

## 展示規則（2026-12-09 使用者裁決，沉澱於本技能）

聖經證道 Streamlit 展示頁一律遵守：

1. **不出現檔案盤點**：頁面不渲染檔案清單／行數／字元數的盤點表或 caption 列。
2. **不出現 metric**：頁面不用 `st.metric` 儀表板列（不顯示檔案數、總行數、總字元等統計卡）。
3. 只呈現：sidebar 子主題選擇（`st.sidebar.radio`）、關鍵字搜尋、選定子主題全文。統計數字僅可出現在對話回覆的驗證證據中，不進展示頁面。
4. 其餘架構慣例依 `toolkit-viz` SSOT A/B/C（單一入口、set_page_config 一次、禁 selectbox/expander/use_container_width）；展示位置在主題自有目錄，不進 `quantum_website`。

驗證測試：`tests/test_bible_tao.py`（斷言展示頁無 `.metric(` 與「檔案盤點」、搜尋列在 sidebar、本檔含本規則）。

演示工具：`demo/`（`app.py` ＋ `src/data.py` ＋ `src/views/topics.py`；同源讀 `references/`；uv 虛擬環境）。

```bash
cd ~/oskill/skills/bible-tao/demo
uv venv .venv && uv pip install --python .venv/bin/python streamlit
.venv/bin/streamlit run app.py
```

## 與其他技能的關係

- `topic-distill`：本技能的蒸餾來源 pipeline（S1–S4 產出 references；S4 須沉澱實作方法）。
- `toolkit-viz`：展示平台 SSOT；本技能展示頁為其獨立/demo 實例，規則以本檔展示規則＋toolkit-viz SSOT 並行。
- 本地來源原件：`~/三目錄/14_宗教與修行/`（聖經證道.pdf、新.odp、美國神父證道-3.pdf 等）。

## 版本

- 1.1.0（2026-12-09）：演示工具重新開發於 `demo/`（uv 環境；搜尋列移入 sidebar 依 toolkit-viz SSOT.B.4；無盤點、無 metric；測試改指向新路徑並斷言 sidebar 元件）。
- 1.0.0（2026-12-09）：初版。由 topic-distill「聖經證道」S5 沉澱建立；新增展示規則「不出現檔案盤點、不出現 metric」（使用者裁決），並同步移除檢視展示頁（`聖經證道_檢視展示/src/views/bible_sermon.py`）的 metric 列與盤點表。RED `tests/test_bible_tao.py` 先行失敗（盤點存在＋技能不存在）→ GREEN。
