---
name: yi-ching
description: Use when 要查閱或延伸易經／易理知識:卦象結構(錯卦、綜卦、互卦、先後天方位)、周易經文與十翼義理、占卜方法(大衍揲蓍、六爻納甲、梅花易數)、納音五行與四柱八字,或來源 repo(YiChing／yijing)的程式與資料資產。Triggers on "易經", "易理", "卦象", "六十四卦", "揲蓍", "六爻", "梅花易數", "納音", "八字", "說卦傳", "yi-ching".
version: 1.0.0
---

# Yi-Ching(易經／易理知識庫)

## 定位

- 把 `phycomp/YiChing` 與 `phycomp/yijing` 兩個 repo 的經文、義理、占卜程式、資料資產蒸餾成 6 份 reference。
- 本技能是**知識型 router**:只做快速路由與使用提醒,細節在各 reference;定量計算或原文引用一律回讀來源檔。
- 來源樹在 `~/易理/`(`YiChing/`、`yijing/`、`topics/`),reference 是 `topics/` 的鏡像。

## 快速路由

| 需求 | Reference |
|---|---|
| 總覽、子主題地圖、來源映射、跨主題結論 | `references/00_索引.md` |
| 八卦／六十四卦二進位、錯綜複雜、八宮世應、先後天方位 | `references/01_卦象與結構.md` |
| 文王易經文、十翼(說卦／序卦／雜卦／繫辭)、噬嗑義理範本 | `references/02_經典文獻與義理.md` |
| 大衍揲蓍、六爻納甲裝卦、梅花易數、程式機率驗證 | `references/03_占卜方法.md` |
| 六十甲子納音、農曆轉換、年／月／日／時柱算法 | `references/04_納音五行與干支.md` |
| Python 套件、Streamlit/Django/PostgreSQL、資料資產、現代化建議 | `references/05_程式實作與資料層.md` |

## 使用須知(最容易踩的坑)

1. **位序**:repo 內的六位二進位字串是「上卦在前、由上往下」(`010001`＝水雷屯);傳統爻序是初爻在下。混用會得到綜卦(上下鏡像)。
2. **資料重複**:`YiChing/build/lib/`、`.ipynb_checkpoints/`、`*.pyc` 是副本;以 `YiChing/iching/` 與正式 notebook 為準。
3. **舊程式**:`YiChing` 是 Python 2 寫法;`yijing` 依賴 Streamlit／Django／PostgreSQL(`herbal`)／`zhdate`,執行前先做相容檢查。
4. **爭議**:大衍蓍法機率有 1:7:5:3 與 1:5:7:3 兩種復原版本;引用時註明版本。
5. **驗證過的程式缺陷**:`yijing/占卜/年月日時起卦.py` 有語法錯誤(`y ao_icon_map`)與變卦下卦切片 `[3:5]`(應 `[3:6]`);`YiChing/iching/iching.py` 的揲蓍是均勻分堆近似,機率不同於傳統值(20 萬次模擬:6:5.1%、7:29.3%、8:44.5%、9:21.1%)。

## 演示工具

- Streamlit 展示 app:`~/oskill/skills/yi-ching/demo/`(`app.py` ＋ `src/data.py` ＋ `src/views/topics.py`,同源讀 `references/`)。
- 虛擬環境預設用 **uv**:
  ```bash
  cd ~/oskill/skills/yi-ching/demo
  uv venv .venv
  uv pip install --python .venv/bin/python streamlit
  .venv/bin/streamlit run app.py
  ```
- 驗證:`py_compile`、`AppTest`(6 個子主題、可切換)、`/_stcore/health` 回 `ok`。
- 架構符合 toolkit-viz 的 Streamlit SSOT:單一入口、無 `pages/`、單選用 `st.radio`、sidebar 列子主題。

## 與其他技能的關係

- **上游 pipeline**:`topic-distill`(S1–S6;本技能是其 S5 產物,演示工具是 S6-B)。
- **演示平台慣例**:`toolkit-viz`(Streamlit 規則 SSOT)、`viz-router`(視覺化家族入口)。
- **來源取得**:`repo-pull`(clone／更新 `~/易理` 的兩個來源 repo)。

## 版本紀錄

- 1.0.0(2026-12-08):初版。沉澱自 `~/易理/topics/` 六份蒸餾檔(來源 `phycomp/YiChing`、`phycomp/yijing`),含 Streamlit 演示工具與網路充實。
