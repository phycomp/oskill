# 模組化房屋／環境／街區 3D 資產設計（2026-11-30）

> 狀態：設計文件（只寫規格，不含產品程式碼、不含模型輸出）。
> 本文件是本階段唯一產出；實作由後續 builder 依本文件執行。

---

## 1. Intent／為什麼做

`skills/local-blender-3d` 目前只能交付**單一展示物件**（`selfbuilt_emblem`：底座＋本體＋環＋頂球），
`generate_model.py` 的 `build_model()` 是硬編碼的一座雕塑，`verify_model.py` 也只認得
`selfbuilt_emblem.*` 這組固定檔名。也就是說：本機已有一套「程序化 Blender → GLB＋.blend＋PNG＋manifest」
的**正確骨架與驗證紀律**，但**沒有任何可重用的模組資產庫**。

要做的事：把這套骨架擴充成一個**模組化資產生產線**，交付三種範圍的成果：

1. **單棟房子模組**（地基、地板、牆、門窗、轉角、屋頂、樓梯、家具）；
2. **環境模組**（地形塊、道路、植被、石頭、圍欄、路燈、水面）；
3. **街區場景**（多棟房屋＋道路＋公共設施的組裝結果）。

為什麼值得做：

- 每一次要做「一棟房子」都得從零寫 `bpy` 腳本，工時不可複用；
- 使用者要求「成本最低」與「版權清楚」，而外部 3D API（Tripo／Meshy／Hyper3D／Frame3D／Adobe）
  在 `local-blender-3d` 已是**紅線**，只能靠本機 Blender 與 CC0 素材；
- 模組化之後，房子、環境、街區共用同一套網格、pivot、命名與 manifest，組裝才可能自動化。

**動機不是「做漂亮渲染」，而是「可重複組裝、可驗證、授權可追溯」。**

---

## 2. Goals／Non-goals／Anti-goals

### Goals（做完要能達到）

1. 三種範圍都有交付物：每個模組與每個組裝場景都有 **GLB＋.blend＋manifest**（＋預覽 PNG）。
2. 模組可在**固定網格**上互相拼接：牆接牆、牆接轉角、地板接地基、屋頂蓋牆，接縫允許 5–15 mm 重疊。
3. 每個模組的 **pivot、朝向、地面接觸** 一致且可機器檢查。
4. 每個檔案的 **sha256** 與 manifest 一致；GLB 可被全新 Blender 進程重新載入。
5. 每個資產都有 **provenance／license** 欄位；CC0 有來源與授權紀錄，AI 預設關閉且可稽核。
6. 生產流程可批次執行、可只重生單一 `id`、失敗即非零退出（不吞錯）。
7. 全程**零付費 API、零憑證寫入、零 Docker、零改動 live scene**。

### Non-goals（本階段刻意不做）

- 不做建築施工圖、不做結構計算、不做機電／法規檢討。
- 不做角色 rig、動畫、骨架、物理模擬。
- 不做貼圖美術（第一版以程序化 PBR 純色＋粗糙度／金屬度為主，不引入外部貼圖）。
- 不做 LOD 自動生成、不做碰撞體烘焙、不做光照烘焙。
- 不做雲端渲染、不做 box 服務端部署（沿用既有 `self-hosted-3d.service` 與否由 builder 決定，不在本文件範圍）。
- 不 commit／push、不寫憑證、不呼叫 Atlas／fal／Tripo／Hunyuan。

### Anti-goals（做了就算失敗）

- 把房屋模組講成「可施工」或「建築師簽證圖」。
- 用 AI 一次生成整棟房子或整條街，讓結果不可重現、不可拼接。
- 把 CC0 素材當成「自有」，不記 `source_url`／`license`／`download_date`／`sha256`。
- 覆寫 `/home/sam/house-design/output/house-mcp.blend` 或任何使用者正在開的 live scene。
- 為了趕時間跳過 GLB 重載驗證，或用 broad `try/except` 掩蓋失敗。
- 把 `.blend`／`.glb` 二進位大檔直接塞進 git 而不先裁決（見 §11 需確認點）。
- 讓 LLM 直接改頂點／幾何（參數只能走 allowlist 沙箱，這是 `local-blender-3d` 既有紅線）。

---

## 3. Constraints（硬約束）

### 3.1 成本

- 本機 Blender 免費；CC0 素材免費；**AI 生成預設關閉**（付費＝違反「成本最低」）。
- 不做雲端 GPU、不買素材包、不開付費 API。若日後要開 AI，只能「免費額度／已有額度」且先告知 provider／model／預估成本。

### 3.2 版權／授權

- 主體 **100% 程序化自建**（零外部授權風險）。
- CC0 只在授權明確（Kenney、Poly Haven 的 CC0 資產）且能降低工時時使用，並逐筆記錄。
- AI 生成只做 hero landmark，不做可拼接結構模組（結構模組必須可重現、可量測）。
- **注意事實**：`/home/sam/oskill` 目前**沒有 `LICENSE` 檔**（`find` 無結果）。因此「本 repo 自有程式碼與程序化資產的對外授權」尚未宣告，屬待裁決項（§11）。

### 3.3 環境

| 項目 | 實測值 |
|---|---|
| Blender | `/usr/sbin/blender`，**5.2.3 LTS**（build 2026-10-26） |
| 執行模式 | headless：`blender -b --factory-startup --python-exit-code 1 --python ... -- OUTDIR` |
| 平台 | WSL2 / Linux x86_64，`zh_TW.UTF-8` |
| Python | 3.14.10（系統 `python3`） |
| GLTF 匯出 | `bpy.ops.export_scene.gltf(export_format="GLB")`，既有腳本已可用 |

> 文件漂移：`SKILL.md` 寫本機 Blender 5.3.0，實際為 **5.2.3 LTS**。本設計以 5.2.3 為基準；
> 修正 `SKILL.md` 版本號屬後續文件維護，不在本階段改動。

### 3.4 既有 repo 狀態（fetch 檢查結果）

| 項目 | 結果 |
|---|---|
| repo | `/home/sam/oskill`（remote `https://github.com/phycomp/oskill.git`） |
| 目前 branch | `main`，追蹤 `origin/main` |
| `git fetch origin --prune` | 成功，exit 0，無新 ref、無刪除 ref |
| `origin/main...HEAD` | `0 0`（不前不後，無新 commits） |
| HEAD | `e056c25 feat(research): 收錄 skillevolve-sg 論文與實驗成果`（2026-11-30 06:07 +0800） |
| working tree | **骯髒，但與本任務無關**：`research/skillevolve-sg/` 下有 12 個已修改檔與多個未追蹤的 graphify 產物 |
| LICENSE | **無 LICENSE／COPYING 檔** |
| graphify 圖譜 | 根目錄**無** `graphify-out/`；僅 `research/skillevolve-sg/graphify-out/`（子專案），故採常規唯讀探索 |
| skills 數 | 143 個 |

**工作規則**：`research/skillevolve-sg/` 的髒檔是別人未提交的成果，**不得 reset／checkout／清理**。

### 3.5 SAFE_MODE

環境中**未偵測到 `SAFE_MODE` 變數**（`env | grep -i safe` 無結果）。因此本設計以「預設安全模式」自我約束：

- 只寫 `/home/sam/oskill` 內的路徑（`docs/`、`dist/`、`build/`、`assets/`）與使用者明示的 `~/3d-deliverables/`；
- 拒絕任何輸出目錄落在 `house-design/output/` 或含 `house-mcp.blend` 的路徑；
- 不呼叫網路（除 CC0 下載需人工授權的階段）、不寫憑證、不 commit／push。

### 3.6 其他

- 一次 `blender -b` 進程有時間成本；量產一律「一個模組一個 factory-startup 進程」，不把算圖／GLB／存檔塞進單一長指令。
- 硬表面 Bevel 在 SubSurf 之前；零件接縫重疊 5–15 mm；圓柱／球／環 `shade_smooth()`。
- enum 不硬編碼（引擎、Boolean solver 皆先讀 `enum_items`）。

---

## 4. Approaches（比較與裁決）

### 4.1 三條路線

| 路線 | 成本 | 版權風險 | 可重現 | 外觀 | 可拼接 | 工時 |
|---|---|---|---|---|---|---|
| **A. 程序化自建（bpy）** | 0 元 | 零（自有） | 高（同腳本同輸出） | 中（幾何乾淨、偏樸素） | 高（尺寸可參數化） | 中～高（hero 物件較費工） |
| **B. CC0 目錄（Kenney／Poly Haven）** | 0 元 | 低但需記錄（CC0 仍要存證；部分 pack 混 CC BY） | 高（檔案固定） | 高（美術品質好） | 低～中（尺寸／pivot 不齊，需重對齊） | 低（下載即用） |
| **C. AI 生成（Tripo／Hunyuan／fal 等）** | 付費 | 中～高（商用條款、訓練資料爭議） | 低（同 prompt 不同結果） | 最高 | 低（不可控網格、pivot 亂） | 低（但審查與修模成本高） |

### 4.2 為什麼不選單一路線

- **純 A**：最安全，但植被／石頭／貼圖這類「自然雜亂」用程序化做很費工且不真實，性價比低。
- **純 B**：省工，但 CC0 素材尺寸與 pivot 不統一，硬要拼接會產生縫隙與縮放誤差；且整棟房子用 CC0 拼，風格容易碎裂。
- **純 C**：外觀最好，但付費、不可重現、不可拼接、授權與成本都不符合「成本最低＋版權清楚」；且 `local-blender-3d` 已把外部 3D API 列為紅線。

### 4.3 裁決：依成本與授權分層混合（使用者已選）

```
第 0 層（主體，100%）：程序化自建 ── 所有結構模組（地基/地板/牆/門窗/轉角/屋頂/樓梯/家具/道路/圍欄/路燈）
第 1 層（選配，CC0）  ：Kenney／Poly Haven ── 僅植被、石頭、少量貼圖；逐筆 provenance
第 2 層（預設關閉，AI）：僅 hero landmark ── 例如街區中央的紀念碑；需免費/已有額度＋事前告知
```

分層理由：

1. **結構模組必須可量測、可拼接、可重現** → 只能程序化（A）。
2. **自然散佈物（樹、石、草）用 CC0 最省工**，且 Kenney／Poly Haven 的 CC0 授權明確、可商用、可修改 → 選 B，但**只當素材，不當結構**。
3. **hero 物件**是唯一「值得為外觀付一次成本」的位置，且不參與拼接 → 允許 C，但預設關閉、需明示成本。
4. 如此「授權風險」集中在可控的第 1 層（有紀錄）與第 2 層（有閘門），第 0 層零風險。

---

## 5. 已決定的 how（實作契約）

以下為**已定案**，builder 不需再問；標「建議」者為設計判斷，可依現場微調但需在 PR 說明。

### 5.1 來源 repo 與產出位置

- 開發 repo：`/home/sam/oskill`（唯一 git 鏈，branch `main`）。
- 新增子目錄（建議）：`skills/local-blender-3d/{scripts,assets,blocks,dist,build}`。
- 交付物根目錄：`dist/`（repo 內），另可鏡射到 `~/3d-deliverables/output/`（既有慣例，但該目錄目前不存在，需 `mkdir`）。
- **禁止**輸出到 `/home/sam/house-design/`（該目錄目前不存在；保留為防禦性 guard）。

### 5.2 單位、座標、網格

| 項目 | 決定 |
|---|---|
| 單位 | 1 Blender unit = 1 公尺（glTF 標準公尺） |
| 上方向 | **+Z** |
| 正面方向 | **+Y**（門／窗朝 +Y；旋轉以 Z 軸） |
| 結構網格 | **4.0 m**（bay）；半格 2.0 m（門窗／轉角用） |
| 高度層 | 地板／地基 0.3 m；牆高 2.8 m；屋頂 1.2–2.0 m |
| Snapping 容差 | 0.001 m（1 mm） |
| 接縫重疊 | 5–15 mm（避免 z-fighting 與縫隙） |

### 5.3 Pivot 公約（統一，兩種模式）

1. **可拼接模組（tiling）**：pivot = **底面足跡中心**，`z = 0` 貼地；模組在 X／Y 上對稱
   （`x ∈ [-w/2, +w/2]`、`y ∈ [-d/2, +d/2]`、`z ∈ [0, h]`）。
   → 放置方式：`location = 格心 (4i+2, 4j+2, level_z)`，`rotation_euler.z = k·90°`。
2. **散佈物（scatter：樹、石、草、路燈、長椅）**：pivot = **地面接觸點**（`x=y=0, z=0`），
   足跡可非對稱；繞 Z 旋轉即自然變化。

兩者共同要求：**物件 transform 已 apply**（`scale=(1,1,1)`、`rotation=(0,0,0)`、原點在宣告位置），
GLB 匯出不得帶非單位縮放。

### 5.4 命名規則

```
<scope>_<category>_<variant>_<W>x<D>x<H>.<ext>
```

- `scope` ∈ `house | env | block`
- 尺寸以**公分整數**表示，`x` 為分隔（避免小數點在檔名中的歧義）
- 例：`house_wall_solid_400x20x280.glb`、`env_tree_medium_300x300x500.glb`、
  `house_door_panel_90x4x210.glb`
- `id` 欄位 = 檔名去副檔名，全域唯一；regex：`^(house|env|block)_[A-Za-z0-9]+(_[A-Za-z0-9]+)*_(\d+x){2}\d+$`
  - 大小寫約定：`scope`/`category` 與一般 `variant` 用小写；**大寫僅保留給幾何形態標記**（如 `corner_L`、`corner_T` 的 `L`/`T`），不得用在其他位置，以免在大小寫不敏感檔案系統上產生歧異（`corner_L` 與 `corner_l` 不得並存）。
- 材質命名：`MAT_<scope>_<name>`，例 `MAT_house_wall_plaster`
- Blender 物件命名：`GEO_<id>`（幾何）、`STAGE_*`（僅預覽用，**不進 GLB**）

### 5.5 目錄結構（建議）

```
skills/local-blender-3d/
├─ scripts/
│  ├─ generate_modular_assets.py     # 模組產生器（單模組／批次）
│  ├─ verify_modular_assets.py       # QA gate
│  ├─ assemble_block.py              # 街區組裝
│  └─ lib/
│     ├─ modules_house.py            # 各 category 的 builder
│     ├─ modules_env.py
│     ├─ manifest.py                 # schema 組裝／驗證
│     ├─ provenance.py               # 授權欄位與來源登錄
│     └─ stage.py                    # 相機／燈光／算圖（沿用 generate_model.py 手法）
├─ assets/
│  ├─ modules/{house,env}/           # 模組定義（可為 python builder 或參數 json）
│  ├─ library/                       # CC0 原始素材（含 LICENSE 檔）
│  │  ├─ kenney/<pack>/
│  │  └─ polyhaven/<asset>/
│  ├─ licensing/sources.json         # 來源登錄表（source_url/license/download_date/sha256）
│  └─ references/                    # AI hero 來源紀錄（預設空）
├─ blocks/
│  └─ <block_name>.layout.json       # 街區擺放清單（module_id + cell + rotation + level）
├─ build/                            # 中間產物（gitignore）
└─ dist/
   ├─ modules/{house,env}/<id>/{<id>.glb,<id>.blend,<id>.png,<id>.manifest.json}
   ├─ blocks/<block_name>/{<name>.glb,<name>.blend,<name>.png,<name>.manifest.json}
   └─ manifests/index.json           # 彙總索引（所有 id → manifest 相對路徑）
```

### 5.6 Manifest schema（模組）

`schema_version: "modular-asset/1"`。必填欄位：

```json
{
  "schema_version": "modular-asset/1",
  "id": "house_wall_solid_400x20x280",
  "scope": "house",
  "category": "wall",
  "variant": "solid",
  "dimensions_m": { "w": 4.0, "d": 0.2, "h": 2.8 },
  "pivot": {
    "mode": "footprint_center_ground",
    "location": [0.0, 0.0, 0.0],
    "axes": { "up": "+Z", "front": "+Y" }
  },
  "grid": { "cell_m": 4.0, "snap_m": 0.001 },
  "ground_contact": { "min_z": 0.0, "tolerance_m": 0.001 },
  "geometry": {
    "vertices": 0,
    "polygons": 0,
    "objects": [ { "name": "GEO_house_wall_solid_400x20x280", "vertices": 0, "polygons": 0 } ]
  },
  "materials": [
    { "slot": 0, "name": "MAT_house_wall_plaster",
      "pbr": { "base_color": [0.82, 0.80, 0.76], "metallic": 0.0, "roughness": 0.85 } }
  ],
  "uv": { "mode": "box_projected", "texel_density_m": 1.0 },
  "collision": { "mode": "none" },
  "provenance": {
    "origin": "procedural",
    "author_tool": "bpy 5.2.3",
    "source_url": null,
    "license": "self-owned (repo author)",
    "license_file": null,
    "download_date": null,
    "sha256_source": null,
    "ai": { "enabled": false, "provider": null, "model": null,
            "prompt_id": null, "cost_estimate": null }
  },
  "files": [
    { "name": "house_wall_solid_400x20x280.glb", "role": "glb", "bytes": 0, "sha256": "" },
    { "name": "house_wall_solid_400x20x280.blend", "role": "blend", "bytes": 0, "sha256": "" },
    { "name": "house_wall_solid_400x20x280.png", "role": "preview", "bytes": 0, "sha256": "" }
  ],
  "generated_at": "2026-11-30T00:00:00Z",
  "generator": { "script": "generate_modular_assets.py", "version": "1", "blender": "5.2.3" }
}
```

### 5.7 Manifest schema（街區）

```json
{
  "schema_version": "modular-block/1",
  "id": "block_residential_4x4",
  "scope": "block",
  "grid_m": 4.0,
  "instances": [
    { "module_id": "house_wall_solid_400x20x280", "cell": [2, 3], "level": 0,
      "rotation_z_deg": 90, "module_sha256": "" }
  ],
  "modules_used": ["house_wall_solid_400x20x280"],
  "provenance_summary": { "procedural": 0, "cc0": 0, "ai_generated": 0 },
  "files": [ ... 同上 ... ],
  "generated_at": "...",
  "generator": { ... }
}
```

- `instances[].module_sha256` 必填：組裝前先驗證模組 GLB 未被偷改。
- `provenance_summary` 由 `instances` 對照各模組 manifest 自動彙總。

### 5.8 Provenance／license 規則（機器可檢查）

| `origin` | 必填 | 禁止 |
|---|---|---|
| `procedural` | `license`（`self-owned (repo author)`） | 標成 CC0 或他人授權 |
| `cc0` | `source_url`、`license`（`CC0-1.0`）、`download_date`（ISO 8601）、`sha256_source`、`license_file`（pack 內 LICENSE 路徑） | 標成 `self-owned`；缺 `sha256_source` |
| `ai_generated` | `ai.enabled=true`、`ai.provider`、`ai.model`、`ai.cost_estimate`、`license`（依 provider 條款）、`source_url`（生成紀錄） | 用於 `category ∈ {foundation, floor, wall, roof, stair, road, fence}` 等結構類 |

`sources.json` 條目格式：

```json
{
  "source_url": "https://kenney.nl/assets/...",
  "license": "CC0-1.0",
  "download_date": "2026-11-30",
  "sha256": "<pack 或單檔 sha256>",
  "local_path": "assets/library/kenney/<pack>",
  "license_file": "assets/library/kenney/<pack>/License.txt",
  "notes": "只取 tree/bush，不含 mixed-license 子項"
}
```

---

## 6. 模組清單（第一版範圍）

> 尺寸為**目標外框**（cm），實際幾何可在 ±5% 內微調；`pivot` 依 §5.3。

### 6.1 房子（`house`，13 類）

| category | variant | 目標尺寸 WxDxH (cm) | 說明 |
|---|---|---|---|
| foundation | `slab` | 400x400x30 | 地基板，頂面 z=30 |
| foundation | `strip` | 400x20x30 | 條形基礎 |
| foundation | `pier` | 40x40x60 | 獨立墩 |
| floor | `tile_wood` | 400x400x10 | 木地板塊 |
| floor | `tile_concrete` | 400x400x10 | 混凝土板 |
| floor | `deck` | 400x400x10 | 戶外木平台（含縫） |
| wall | `solid` | 400x20x280 | 實牆，兩面材質槽 |
| wall | `half` | 400x20x140 | 半牆／矮牆 |
| wall | `door_opening` | 400x20x280 | 預留門洞 90x210 |
| wall | `window_opening` | 400x20x280 | 預留窗洞 120x140（sill 90） |
| wall | `corner_L` | 200x200x280 | L 轉角 |
| wall | `corner_T` | 400x200x280 | T 接頭 |
| wall | `pillar` | 20x20x280 | 柱 |
| roof | `gable` | 400x400x180 | 雙斜屋頂（含簷口 5 cm） |
| roof | `hip` | 400x400x180 | 四斜 |
| roof | `flat_parapet` | 400x400x120 | 平屋頂＋女兒牆 |
| roof | `eave` | 400x20x20 | 簷口條 |
| stair | `straight` | 120x400x280 | 直跑 12 階（踏步 30/17） |
| stair | `landing` | 400x400x20 | 平台 |
| stair | `railing` | 400x5x100 | 欄杆段 |
| opening | `door_panel` | 90x4x210 | 門板（含把手簡化） |
| opening | `door_frame` | 100x10x220 | 門框 |
| opening | `window_frame` | 130x10x150 | 窗框 |
| opening | `window_glass` | 120x2x140 | 玻璃片（透明材質） |
| furniture | `table` | 120x80x75 | 桌 |
| furniture | `chair` | 45x45x90 | 椅 |
| furniture | `bed` | 160x200x60 | 床 |
| furniture | `shelf` | 100x35x180 | 層架 |
| furniture | `kitchen_counter` | 200x60x90 | 廚房檯 |
| furniture | `sofa` | 200x90x80 | 沙發 |

**最少可組一棟**：4×`foundation_slab` + 16×`floor_tile_*` + 12×`wall_solid` + 4×`wall_corner_L`
+ 1×`wall_door_opening` + 2×`wall_window_opening` + 1×`roof_gable` + 1×`stair_straight`。

### 6.2 環境（`env`，7 類）

| category | variant | 目標尺寸 (cm) | 說明 |
|---|---|---|---|
| terrain | `flat` | 400x400x20 | 平地塊，頂面 z=20 |
| terrain | `slope` | 400x400x100 | 15° 斜坡 |
| terrain | `mound` | 400x400x120 | 土丘 |
| terrain | `cliff` | 400x400x200 | 崖邊 |
| road | `straight` | 400x800x10 | 直路（含標線） |
| road | `curve_90` | 400x400x10 | 90° 彎 |
| road | `intersection` | 400x400x10 | 十字路口 |
| road | `sidewalk` | 400x150x12 | 人行道 |
| road | `curb` | 400x15x15 | 路緣石 |
| vegetation | `tree_small` | 200x200x400 | 小樹（建議 CC0 或程序化低模） |
| vegetation | `tree_medium` | 300x300x600 | 中樹 |
| vegetation | `tree_large` | 400x400x900 | 大樹 |
| vegetation | `bush` | 120x120x80 | 灌木 |
| vegetation | `grass_patch` | 200x200x5 | 草叢片 |
| vegetation | `hedge` | 400x60x100 | 綠籬段 |
| rock | `boulder_a/b/c` | 150x120x100 等 | 巨石（CC0 首選） |
| rock | `gravel` | 200x200x8 | 碎石片 |
| fence | `post` | 10x10x120 | 欄杆柱 |
| fence | `rail` | 400x5x8 | 橫桿段 |
| fence | `gate` | 400x10x120 | 門扇 |
| lamp | `street` | 30x30x450 | 路燈（含燈罩） |
| lamp | `bollard` | 15x15x80 | 矮柱燈 |
| water | `pond` | 400x400x15 | 水池塊 |
| water | `stream` | 400x200x15 | 溪流段 |
| water | `fountain` | 300x300x150 | 噴泉基座 |

### 6.3 街區（`block`，組裝場景）

| 項目 | 內容 |
|---|---|
| `block_residential_4x4` | 4×4 基地（16 格 × 16 格 = 64×64 m）；4 棟房屋（各 3×3 格）＋中央道路環＋人行道 |
| `block_park` | 8×8 格公園：草皮＋樹×8＋水池＋長椅＋步道 |
| `block_plaza` | 公共廣場：鋪面＋噴泉＋路燈×4＋長椅×4＋告示牌（**hero landmark 可選 AI**） |
| 公共設施模組 | `bench`（180x60x45）、`trash_bin`（40x40x90）、`bus_stop`（400x150x250）、`signpost`（40x10x250） |

街區不新增「新幾何類型」，全部由 §6.1／§6.2 模組實例化；只有少數公共設施（bench／bin／signpost）
屬 `house` scope 之外的 `block` 類，需各自有 GLB＋blend＋manifest。

---

## 7. 交付流程（pipeline）

```
             ┌──────────────────────────────┐
             │ generate_modular_assets.py    │
             │  --scope house|env|block      │
             │  --only <id> | --all          │
             └──────────────┬───────────────┘
                            │ 每模組一個 factory-startup 進程
                            ▼
        dist/modules/<scope>/<id>/{glb,blend,png,manifest.json}
                            │
                            ▼
             ┌──────────────────────────────┐
             │ verify_modular_assets.py      │  ← QA gate（§8）
             │  --dir dist --report          │
             └──────────────┬───────────────┘
                            │ 全通過才繼續
                            ▼
             ┌──────────────────────────────┐
             │ assemble_block.py             │
             │  --layout blocks/<n>.json     │
             └──────────────┬───────────────┘
                            ▼
        dist/blocks/<name>/{glb,blend,png,manifest.json}
                            │
                            ▼
             verify_modular_assets.py --dir dist/blocks
                            │
                            ▼
                  dist/manifests/index.json
```

### 7.1 `generate_modular_assets.py`（擴充或新檔）

- **決定：新增 `generate_modular_assets.py`，不改 `generate_model.py`。**
  理由：`generate_model.py` 是 `local-blender-3d` 已驗證的單物件交付路徑（含 `box_service.py`
  會複製使用），改它會破壞既有 smoke test 與 box 服務契約。
- 共用邏輯抽到 `scripts/lib/`：`stage.py`（相機／三點光／算圖）、`manifest.py`、`provenance.py`；
  由新舊腳本同時 import，避免複製貼上。
- 介面：

```bash
blender -b --factory-startup --python-exit-code 1 \
  --python scripts/generate_modular_assets.py -- \
  --out dist --scope house --only house_wall_solid_400x20x280

blender -b --factory-startup --python-exit-code 1 \
  --python scripts/generate_modular_assets.py -- --out dist --scope env --all
```

- 每個模組：`clear_scene()` → `build_<category>_<variant>()` → apply transform →
  `save_as_mainfile(compress=True)` → 選取 `GEO_*` 匯出 GLB（`use_selection=True`，排除 `STAGE_*`）→
  算圖 PNG（3/4 視角；`MODEL_RES`、`MODEL_SAMPLES` 沿用環境變數）→ 寫 manifest。
- 批次模式結束後寫 `dist/manifests/index.json`。
- 環境變數沿用：`MODEL_ENGINE`、`MODEL_SAMPLES`、`MODEL_RES`；新增 `ASSET_STRICT=1` 讓警告升級為錯誤。

### 7.2 `verify_modular_assets.py`

- 讀 `dist/**/*.manifest.json`，逐項跑 §8 的 gate。
- 任一失敗：印 `VERIFY_FAIL <id> <reason>`，exit 1；全過：`VERIFY_OK <n> modules`。
- `--report <path>` 輸出 JSON 摘要（供 CI／人審）。
- 不得吞錯（no broad except）。

### 7.3 `assemble_block.py`

- 讀 `blocks/<name>.layout.json`：`{ "name": "...", "grid_m": 4.0, "instances": [ {module_id, cell, level, rotation_z_deg} ] }`。
- 先驗證每個 `module_id` 的 GLB 存在且 sha256 與 manifest 相符（`module_sha256`）。
- 在單一 scene 以 `bpy.ops.import_scene.gltf` 匯入並依 `cell`／`level`／`rotation` 放置；
  匯出街區 GLB（全部實例合併為一個 GLB，`use_selection=True`）＋ `.blend`＋預覽 PNG＋block manifest。
- 不 flatten 成單一 mesh（保留物件可追溯）；必要時以 collection 分組。

### 7.4 預覽圖

- 預設 720×720、Cycles 32 samples（沿用 `generate_model.py`）。
- 模組：3/4 視角＋正面；街區：俯視＋45° 鳥瞰。
- 多視角之間用 `ImageChops.difference(...).getbbox()` 檢查不為 `None`（相機有動）。

### 7.5 manifest／sha256

- 每個交付檔（glb／blend／png）都算 `sha256` 與 `bytes` 寫入 manifest。
- `index.json` 只放 `id → manifest 相對路徑 → 三個檔的 sha256`，供組裝與 CI 比對。

---

## 8. QA gate（全部通過才算交付）

| # | 檢查 | 判定 |
|---|---|---|
| 1 | GLB magic `glTF`、version 2、header length == 檔案大小、第一個 chunk 是 JSON 且可解析 | 硬失敗 |
| 2 | GLB `meshes`／`buffers` 非空 | 硬失敗 |
| 3 | 全新 Blender 進程重載 `.blend`，mesh 頂點總數 == manifest | 硬失敗 |
| 4 | 全新進程重新 import `.glb`，頂點數 > 0，且重新 import 後的世界外框與 `.blend` 各軸差 ≤ 1 cm | 硬失敗 |
| 5 | 外框尺寸與 `dimensions_m` 差 ≤ 1 cm | 硬失敗 |
| 6 | `ground_contact.min_z` 與 0 差 ≤ 1 mm（貼地模組） | 硬失敗 |
| 7 | 物件 transform 已 apply：`scale≈(1,1,1)`、`rotation≈0`、origin 在宣告 pivot（≤1 mm） | 硬失敗 |
| 8 | 朝向：+Z 上、+Y 前；無負縮放（det > 0） | 硬失敗 |
| 9 | 每個 mesh 至少 1 個 UV layer；每個 mesh 至少 1 個 material slot；無遺失貼圖（第一版無外部貼圖） | 硬失敗 |
| 10 | manifest 必填欄位齊全（§5.6／§5.7 全部 key） | 硬失敗 |
| 11 | 授權欄位完整（§5.8）；CC0 缺 `source_url`／`sha256_source` 即失敗；AI 用於結構類即失敗 | 硬失敗 |
| 12 | 所有 `files[].sha256` 與實檔相符；`bytes` 相符 | 硬失敗 |
| 13 | 預覽 PNG 非單色（像素 range > 0.02）；多視角像素差 `getbbox() != None` | 硬失敗 |
| 14 | 命名符合 regex、`id` 全域唯一、無 `STAGE_*` 進 GLB | 硬失敗 |
| 15 | 輸出目錄不在 `house-design/`、不含 `house-mcp.blend`；無網路呼叫；無外部 3D API | 硬失敗 |
| 16 | GLB 檔案大小 ≤ 20 MB／模組、街區 ≤ 100 MB（超過需在 PR 說明） | 警告→`ASSET_STRICT=1` 時失敗 |
| 17 | 每個模組都有 `.glb`＋`.blend`＋`.png`＋`.manifest.json` 四件套 | 硬失敗 |

> **第 4 項說明（2026-11-30 修正）**：原規格寫「頂點數與 blend 差 ≤ 1%」，但 glTF 2.0 匯出會在法線／UV 接縫處拆分頂點（實測單一 cube 96 → 384，剛好 4 倍），
> 原始頂點數相等在技術上不可能成立，且既有 `verify_model.py` 也只要求 `glb_verts > 0`。
> 因此改為「頂點數 > 0＋重新 import 後的世界外框與 `.blend` 各軸差 ≤ 1 cm」，
> 在不放寬「擋掉空／壞 GLB」意圖的前提下，成為可通過的等價幾何完整性檢查。

---

## 9. 留給實作者的細節（builder 可自行決定）

1. `scripts/lib/` 的模組拆分粒度（一個 category 一檔或一檔全包）。
2. 幾何細節：倒角寬度、窗框厚度、欄杆柱數、樹的枝幹分枝數。
3. 材質顏色數值（只要 manifest 記錄 `base_color/metallic/roughness`，且不引入外部貼圖）。
4. `blocks/*.layout.json` 的實際擺法（房屋位置、道路走向、樹的座標）——但必須只用 §6 模組。
5. 批次執行的平行度（`xargs -P` 或序列）；單一 `blender -b` 進程不可平行搶同一輸出目錄。
6. `index.json` 的排序與 `generated_at` 格式細節（建議 UTC ISO 8601）。
7. 是否把 `dist/` 加入 `.gitignore`（若使用者裁決二進位不進 git，則 `dist/` 應忽略，只提交 manifest 與 layout）。
8. 是否鏡射到 `~/3d-deliverables/output/`（既有慣例，但目前目錄不存在）。
9. 預覽 PNG 是否進 git（同上，取決於 §11 裁決）。
10. 模組 builder 的內部函式命名（`build_wall_solid()` 等），只需遵守 §5.4 的輸出名。

---

## 10. 風險與明確宣告

### 10.1 風險

| 風險 | 影響 | 緩解 |
|---|---|---|
| 模組尺寸漂移導致拼接縫隙 | 街區出現破洞 | QA #5/#6 硬檢查；4 m 網格＋1 mm snap |
| CC0 pack 內混入 CC BY 子項 | 授權污染 | 逐檔登錄 `sources.json`；只取明確 CC0 子目錄 |
| repo 無 LICENSE，交付物授權未定 | 對外散布有爭議 | 列為 §11 待確認；預設「僅本機使用、不散布」 |
| 二進位大檔進 git | repo 膨脹 | 預設 `dist/` gitignore，只提交 manifest／layout（待裁決） |
| Blender 版本漂移（SKILL 寫 5.3、實際 5.2.3） | 腳本假設失效 | manifest 記錄實際 `blender` 版本；enum 不硬編碼 |
| 街區 GLB 過大 | 載入慢 | QA #16 大小上限；必要時分 collection 匯出 |
| AI 生成被誤用於結構 | 不可重現、授權不明 | §5.8 硬擋：結構 category 禁用 `ai_generated` |
| 誤觸 live scene | 使用者工作遺失 | §3.5 guard：輸出目錄白名單＋路徑拒絕 |

### 10.2 明確宣告（必須隨交付物一起出現）

> **本專案產出的房屋、環境與街區模型是視覺化／遊戲用資產，不是建築師簽證圖，不可用於施工。**
> 任何實際建造需由當地建築師、結構技師與機電技師簽證並經建管審查。
> 行銷文案、檔名、README、manifest 的 `notes` 都不得暗示「可施工」或「符合建築法規」。

---

## 11. 需使用者確認的點

1. **repo LICENSE**：`/home/sam/oskill` 無 LICENSE 檔。交付物（程序化資產與腳本）要採哪種授權？
   建議：程式碼 MIT、產出資產 CC BY 4.0（需署名）或全部 proprietary（僅自用）。未定前預設「僅本機使用」。
2. **二進位是否進 git**：`dist/**/*.glb`／`*.blend`／`*.png` 要提交，還是只提交 manifest＋layout＋builder？
   建議：`dist/` 進 `.gitignore`，只提交 `assets/`（定義）、`blocks/`（layout）、`dist/manifests/`（索引），
   避免 repo 膨脹；必要時另用 release 或 LFS。
3. **CC0 下載授權**：是否允許本階段之後由 builder 實際下載 Kenney／Poly Haven 資產（需網路）？
   建議：允許，但僅限明確 CC0 子目錄，且先寫 `sources.json` 再匯入。
4. **AI hero 是否要開**：目前設計為「預設關閉」。若日後要開，需指定 provider／model／預算上限，
   且僅限 `block_plaza` 的紀念碑類。建議：本階段維持關閉。
5. **街區規模**：`block_residential_4x4`（64×64 m）是否足夠，還是要更大（例如 8×8 格）？
   建議：先做 4×4 驗證 pipeline，再放大。
6. **box 相容性**：是否要求模組也能在 box 的 Blender 4.0.2 產生？
   建議：第一版只保證本機 5.2.3；4.0.2 相容列為後續（enum 差異已在腳本中防禦）。

---

## 12. 本次階段的邊界（已遵守）

- 只寫本文件；**未**寫任何產品程式碼、**未**產生 GLB／.blend、**未**建立 `dist/`。
- **未** commit／push／`git add`。
- **未**呼叫 Atlas／fal／Tripo／Hunyuan 等付費服務。
- **未**修改既有 addon、`~/.config/`、`research/skillevolve-sg/` 的髒檔。
- **未**觸碰 `house-design/`（該目錄目前不存在，guard 僅為防禦）。
