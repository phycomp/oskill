# 2026-12-08 — 易理整合、yi-ching 技能與演示工具

## 沉澱 yi-ching:易理整合、網路充實與 Streamlit 演示工具

- **日期**:2026-12-08
- **類型**:feature + docs
- **涉及技能/檔案**:
  - `skills/yi-ching/SKILL.md` — 新建 v1.0.0
  - `skills/yi-ching/references/00–05` — 6 份蒸餾文件(289 行)
  - `skills/yi-ching/demo/` — Streamlit 演示工具(`app.py`、`src/data.py`、`src/views/topics.py`)

### 變更摘要
1. 將 `phycomp/YiChing` 與 `phycomp/yijing` 整合至 `~/易理`(來源子目錄 + `MD.zip` 解壓至 `yijing/MDs/`)。
2. 依 `topic-distill` S1–S4 蒸餾成 6 份主題文件並網路充實(錯綜複雜、十翼、大衍機率、納音、六爻、梅花易數)。
3. 實測發現並記錄:位序「上卦在前、由上往下」地雷;揲蓍程式機率與傳統不同(20 萬次模擬 6:5.1%、7:29.3%、8:44.5%、9:21.1%,傳統朱熹系為 1:7:5:3);`yijing/占卜/年月日時起卦.py` 有語法錯誤(`y ao_icon_map`)與變卦下卦切片 `[3:5]`(應 `[3:6]`)。
4. S5:建立 `yi-ching` 技能(references 為 `~/易理/topics/` 鏡像)。
5. S6-B:建立 Streamlit 演示工具(uv 建立的 `.venv`;同源讀 `references/`;sidebar radio 列 6 個子主題)。
6. S6-C:FB 貼文草稿 `~/易理/topics/fb_posts/2026-12-08-yi-ching-integration.md`;S6-D 未做。

### 驗證結果
- `py_compile`:`app.py`、`src/data.py`、`src/views/topics.py`:OK
- `AppTest`:OK(6 個子主題選項,可切換至「03 占卜方法」)
- Streamlit health:`/_stcore/health` → `ok`(port 8511)
- `bootstrap.sh --check`:linked=0 missing=0 failed=0
- `check-governance.sh`:GOVERNANCE_OK failures=0
- 網路充實:5 個子主題皆有來源+檢索日期(2026-12-08)

### 上下級鏈影響
- 上級:`topic-distill`(本技能為其 S5 產物;演示工具為 S6-B)。
- 平台慣例:`toolkit-viz`(Streamlit 規則 SSOT)。
- 來源:`repo-pull`(clone/更新 `~/易理` 的兩個來源 repo)。

### 待辦／已有限制
- S6-D(Google Drive 上傳)未做:`gws` 尚未完成 OAuth 授權。
- S6-C 僅草稿,未發布(FB Page Token 未設定)。
- `年月日時起卦.py` 的已知 bug 未修。
