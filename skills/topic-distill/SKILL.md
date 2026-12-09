---
name: topic-distill
description: "主題蒸餾通用 pipeline：特定主題 → 本機找出所有檔案（PDF/MD、md5 去重）→ 分析主題成 subtopics → 蒸餾整合成 md 檔案（含來源註記）→ 逐 subtopic 網路搜尋充實 → 沉澱成技能 references／上傳 Streamlit 網站／發布社群（FB/YouTube/Drive）。Use when the user wants to distill or sediment any topic from local documents into structured md files with web enrichment, then publish to a streamlit website or social media; or mentions 主題沉澱、蒸餾主題、整理文件成主題文檔、泛化貼文流程、topic distillation pipeline; or wants to generalize the topic-post / topological-insulator workflows."
version: "1.3.1"
user-invocable: true
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---
# Topic Distill — 主題蒸餾通用 Pipeline

抽象自兩個前身技能的合併：
- `topic-post`（流程與**發布端**）：本機搜尋 → 主題凝聚 → 貼文產出 → FB/YouTube/Drive 發布
- `topological-insulator`（內容與**沉澱端**）：單主題樹 → subtopic 聚類 → references 蒸餾 → 技能註冊

- **三視圖繪製面（硬鉤子 — 新增，user: topic-distill 三視圖放置 ~/量傳線/三視圖）**：無他靠 — 目標是「繪製三視圖」時載入 `three-view`（skill dir：`.opencode/skills/three-view`，有 `繪製前視圖`/`繪製側視圖`/`繪製上視圖`/`繪製全部視圖(spec, font_size, zoom)` 函式）；資料位置：`~/量傳線/三視圖/`（含 `前視圖.py`/`側視圖.py`/`上視圖.py`/`主要三視圖.py`/`規格.py`）。


兩者差異對照與各階段出處：`references/01_範例對照.md`

## 核心流程（六階段）

```
[主題輸入：主題名 + 來源目錄 + 發布目標]
 → S1 本機檔案發現   關鍵字 find/glob + 排除清單；PDF pdftotext；md5 去重；行數盤點
 → S2 subtopic 聚類  深讀核心檔 → 5–10 個自然聚類；重用已部署資產
 → S3 本地蒸餾成 md  00_索引 + 01..N_子主題.md；來源映射表 + 接口段
 → S4 網路充實       逐 subtopic websearch；日期 + 來源 + 爭議標註；**搜尋主題 並沉澱實作方法**（將搜尋所得的實作方法/步驟/工具沉澱入對應 md，不可只列連結）
 → S5 沉澱（路徑 A） 技能 references + 快速路由 + 索引交叉引用
 → S6 發布（B/C/D）  B: Streamlit 網站｜C: FB/YouTube 貼文｜D: Google Drive — 可多選
```

逐階段指令與產出格式：`references/00_完整流程.md`

## 鐵律（跨階段，違反即返工）

1. **溯源**：蒸餾檔只做路由，定量計算必須回讀原始檔；每份蒸餾檔頭部註明本地來源。
2. **去重**：md5 判重；**同行數 ≠ 重複**（內容可能獨立，須人工鑑別）。
3. **爭議標註**：同行評議未閉合的聲明（如微軟 Majorana 2026）必須附註爭議狀態，不得當定案事實。
4. **Streamlit 架構**：禁 `pages/` 與 `st.navigation`；單一 `app.py` 入口 + `src/views/` 函式模組；`st.set_page_config` 只呼叫一次；**subtopics 清單一律放 sidebar**（`*_sidebar()` 模式，主畫面 `render_*(sel)` 只渲染選定內容；區塊內非主題大檔併入清單當一項，工具型區塊不在此限）；主題內容改**來源檔**（sync_topics.py 以來源覆蓋 repo）；推送一律 `scripts/push.sh`（從 `git remote get-url origin` 推導，**禁止**從 commit author 或目錄名拼湊 owner/repo）。
5. **FB 發文**：需 Consumer/Business App + `pages_manage_posts` Page Token（Games 類型 App 不可用）；貼文先備妥於 `topics/fb_posts/`。

## 快速路由

| 需求 | 讀這份 |
|------|--------|
| 逐階段操作指令、產出格式、錯誤對策 | `references/00_完整流程.md` |
| topic-post vs topological-insulator 差異 + 各階段繼承出處 | `references/01_範例對照.md` |
| topic-post × push-streamlit 正確提示詞範本（5 場景 + 正誤對照） | `references/02_提示詞範例.md` |

## 與其他技能的關係

- `topic-post`：FB/YouTube 貼文格式細節與 find_docs.py 搜尋腳本（發布端專用）
- `quantum-website`：Streamlit 推送、sync 閘門、token 驗證細節（原 push-streamlit，deprecated）
- `ytauto`：YouTube OAuth 上傳（public 預設，上傳後直接公開；2026-12-09 規則）
- `gws-drive-upload`：Drive 上傳
- 本 pipeline S5 的產物即知識型技能（範例：`topological-insulator`）

## 版本

- 1.0.0（2026-11-11）：初版。抽象自 topic-post × topological-insulator 兩個實戰案例。
- 1.1.0（2026-11-11）：新增 `references/02_提示詞範例.md`（topic-post × push-streamlit 五場景提示詞範本，兩輪詰問決策節點定案）。
- 1.2.0（2026-11-11）：鐵律 4 與 S6-B 補「subtopics 一律 sidebar」展示統一規範（quant_sidebar 模式；非主題大檔併入清單；test_app_smoke.py 回歸測試）。
- 1.3.0（2026-11-23）：硬鉤子 — L12 加「三視圖繪製面：載入 `three_view`（資料位置 ~/量傳線/三視圖）」；版本 1.2.0 → 1.3.0。

## 新增功能：Mindmap 網絡圖 (2026-11-13)

### 可選步驟：生成 Mindmap
在 S3 (蒸餾成 md) 之後，可選擇生成 Mermaid mindmap 網絡圖：

```bash
# 僅顯示 (不匯出)
python scripts/gen_mindmap.py <topic_dir> --topic <name>

# 匯出 mindmap (條件式匯出)
python scripts/gen_mindmap.py <topic_dir> --topic <name> --export --output mindmap.md
```

### 條件式匯出規則
- **僅在情境需要時匯出** (如使用者明確要求 mindmap/視覺化)
- 預設僅顯示，不自動匯出
- 匯出格式：Mermaid mindmap 或 JSON
- 輸出檔案：`<topic>_mindmap.md` 或 `<topic>_mindmap.json`

### 觸發條件
- 「mindmap」「心智圖」「網絡圖」「視覺化主題」
- 「topic-mindmap」「mindmap export」「主題展開」

## SVG Mindmap 支援 (2026-11-13)

gen_mindmap.py 現支援 `--format svg`，直接生成 SVG 向量圖：

```bash
# 生成 SVG (僅顯示)
python scripts/gen_mindmap.py <topic_dir> --topic <name> --format svg

# 匯出 SVG
python scripts/gen_mindmap.py <topic_dir> --topic <name> --format svg --export --output mindmap.svg
```

SVG 採用放射狀佈局：中心為主題，周圍環繞 subtopics，含連線與文字標籤。
Logic check: 2026-11-26 (rev-skill / quantum-website 規則搬移)
Logic check: 2026-12-03 (rev-skill / S4 網路充實補充) — 依使用者指示「更新規則 topic-distill 網路充實 需要加上『搜尋主題 並沉澱實作方法』」：S4 由「來源+日期+一句話摘要」擴為「 additionally 沉澱實作方法/步驟/工具入核心內容或新增實作方法段落，並附來源與檢索日期與爭議狀態」；SKILL.md 流程圖 S4 同步；版本 1.3.0→1.3.1。未改 S1–S3、S5–S6 與鐵律。 — 現行引用同步指向 `quantum-website`；僅引用同步，規則語意不變。Gate 0 explicit consent；Gate 1 `topic-distill-qw-move-pre.sha256`；Gate 2 RED `tests/test_quantum_website_rule_move.py`；Gate 3 GREEN；Gate 5 drift 僅預期檔。
