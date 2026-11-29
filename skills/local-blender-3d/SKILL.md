---
name: local-blender-3d
description: Use when asked to produce a 3D model or stand up a 3D modeling service on this WSL2 box or a box desktop with Blender, especially when external 3D APIs, Docker and payment integrations are forbidden and the delivered file must be proven non-empty and intact.
---

# Local Blender 3D

## 概觀

所有幾何與算圖都由本機 Blender 自行完成；box 桌面用原生 Python HTTP 服務 + `systemd --user` 提供建模 API。核心原則：**不碰使用者正在開的場景、不呼叫外部 3D API、不用 Docker、不接金流、交付前一定要驗證檔案**。

房屋交付是視覺化方案：非建築師簽證圖、不可施工。牙模 B 版維持 CC BY-SA 2.1 JP、非臨床用途。這兩個宣告不是附加免責，而是交付物的一部分。

## 使用時機

- 要建立/交付 `.blend`、`.glb`、`.obj`、算圖 PNG，且必須證明不是空殼。
- 要把 box 雲端桌面變成可接受建模工作的服務，但偏好原生部署。
- 看到誘因想用 Tripo / Meshy / Hyper3D / Frame3D / Adobe、`generate_3d`、Docker 或「先跳過測試」時，更要讀本技能。
- 要比較 3D 引擎授權，或判定某個引擎能否放進自建服務時。

不適用：貼圖/材質調色單獨需求（`blender-materials`）、完整鏡頭工作流程（`blender-pro-workflow`）、需要多少錢的估算。

## 檔案位置

```
~/.agents/skills/local-blender-3d/SKILL.md
~/.agents/skills/local-blender-3d/scripts/generate_model.py
~/.agents/skills/local-blender-3d/scripts/verify_model.py
~/.agents/skills/local-blender-3d/scripts/box_service.py
~/.agents/skills/local-blender-3d/scripts/deploy_box_service.sh
~/.agents/skills/local-blender-3d/scripts/transfer_from_box.sh
~/.agents/skills/local-blender-3d/tests/smoke_test.sh
~/.config/opencode/scripts/blender_headless_mcp.py
~/.opencode/skills/local-blender-3d  ->  ../.agents/skills/local-blender-3d
```

交付物放在 `~/3d-deliverables/output/`：`<name>.blend`、`<name>.glb`、`<name>.png`、`<name>.manifest.json`。

## 快速參考

| 目的 | 指令 / 進入點 |
|---|---|
| 本機建模 | `blender -b --factory-startup --python-exit-code 1 --python scripts/generate_model.py -- ~/3d-deliverables/output` |
| 本機驗證 | `python3 scripts/verify_model.py ~/3d-deliverables/output` |
| 算圖檢查 | `python3 ~/house-design/common/check_render.py -- ~/house-design/output/mcp/renders` |
| 部署前煙測 | `bash tests/smoke_test.sh` |
| 無頭 MCP bridge（僅人工檢視场景，不用於量產建模） | `blender -b --python ~/.config/opencode/scripts/blender_headless_mcp.py`；停止：`touch /tmp/opencode/blender-mcp-stop` |
| box 服務狀態 | `systemctl --user status self-hosted-3d.service` |
| box 服務健康檢查 | `curl -s http://127.0.0.1:8765/health` |
| 提交工作 | `curl -s -X POST http://127.0.0.1:8765/generate -H 'Content-Type: application/json' -d '{"id":"demo"}'` |
| 查結果 | `curl -s http://127.0.0.1:8765/job/<id>` |
| 取檔 | `curl -s http://127.0.0.1:8765/files/<id>/<name> -o <name>`（box 內），再用 `transfer_from_box.sh` 回本機 |
| 回傳本機 | `bash scripts/transfer_from_box.sh local.b64 ~/3d-deliverables/output/<name>.glb` |

`box` 服務進入點是 **box shell 內的 `127.0.0.1:8765`**，由 `self-hosted-3d.service` 常駐；端點只有 `/health`、`/generate`、`/job/<id>`、`/files/<id>/<name>`。不對公網開放，走 box MCP shell 操作即可。既有 `/workspace/3d/` 是使用者既有服務，重複使用前先讀、不要覆寫；本技能的新服務 root 是 `/workspace/3d-native/`。

## 實作要點

1. 本機 Blender 是 `/usr/sbin/blender`（5.3.0）；box 是 `/usr/bin/blender`（4.0.2）。一律用 `--background --factory-startup` 獨立進程，**不要改使用者 live scene**（例如 `/home/sam/house-design/output/house-mcp.blend`）。加 `--python-exit-code 1` 避免 Python 例外被 Blender 吞掉。
2. enum 絕不硬編碼：先讀 `[e.identifier for e in prop.enum_items]` 或用 try/except 逐一試 `BLENDER_EEVEE_NEXT`、`BLENDER_EEVEE`、`CYCLES`；Boolean solver 同理。本機 5.3 與 box 4.0.2 的 enum 不同。
3. 零件接縫要互相重疊 5–15 mm；圓柱/球/環 `shade_smooth()`；硬表面 Bevel 在 SubSurf 之前。
4. box 服務只綁 `127.0.0.1`、目前只接受 `id`/`note`；禁止 arbitrary `script`/`code` 欄位與 `0.0.0.0` + 無驗證 `/exec`。若要接受造型參數，只能以 allowlist 注入到 **參數沙箱副本**，先做 `check_params` 一致性檢查再交給產生器；LLM 不直接碰幾何。
5. 無頭 MCP bridge 不是量產入口：`blender -b` 沒有 window manager / 事件迴圈，addon 的 `start()` 會拒絕；`blender_headless_mcp.py` 自己建 socket/thread 並手動 drain 佇列，才可在無 X/Wayland 下運作。它只供人工檢視模型，量產建模一律走純 `bpy` 背景腳本，避免場景污染與 180s 指令逾時。
6. 回傳檔案：box 上 `base64 -w 76`，用 `box.read_file` 分頁讀，本地 `base64 -d`，再比對 manifest 的 sha256。MCP 只保證文字通道，不保證二進位完整。

## 引擎比較與授權（必須含）

| 引擎／工具 | 授權 | 授權要點 | 本情境判定 |
|---|---|---|---|
| Blender 5.3／4.0 | GPL-2.0-or-later | 可商用；GPL 只約束散布修改版 Blender 本體，不感染 `.blend`、SVG、算圖與自有程式碼 | **首選**，兩端都已裝 |
| FreeCAD | LGPL-2.0+（部分模組 GPL） | 可當函式庫；GPL 模組需注意 | 僅補工程精度／參數式 CAD |
| OpenSCAD | GPL-2.0-or-later | 修改後散布需開源 | 純 CSG 建模備選 |
| Godot 4 | MIT | 可商用、可改、無 royalties；商標另計 | V2 輕量預覽前端 |
| Three.js | MIT | 同上 | 網頁預覽 GLB |
| Babylon.js | Apache-2.0 | 含專利授權條款 | 網頁預覽備選 |
| Unity | 專有商業授權，Personal 有營收門檻 | 需接受條款、原始碼不可得 | 不適合（條款＋金流） |
| Unreal Engine | 專有 EULA，門檻以下免費／以上抽成 | 門檻與抽成會調整，依官方現行 EULA | 不適合 |
| Maya／3ds Max／SketchUp Pro／Houdini | 專有訂閱 | 付費、輸出限制 | 跳過（金流紅線） |
| Tripo／Meshy／Hyper3D／Frame3D／Adobe 3D API | 外部雲端服務條款 | 非本地、可直接產模 | **明確禁止** |

「可商用」不等於「修改後免開源」，也不等於「可以接到付費服務」；部署前以官方最新條款核對一次。Blender 的正確授權是 **GPL-2.0-or-later**，不是 GPL-3.0-only。

## 驗證（不可省略）

- `manifest.total_vertices > 0`、`total_polygons > 0`、bbox 有實際尺寸。
- GLB magic 必為 `glTF`、version=2、header length 等於檔案大小，JSON chunk 可解析。
- 用全新 Blender 進程重新載入 `.blend` 與重新 import `.glb`，比對 vertex 數。
- PNG 不是單色：算像素 min/max 與變異量。
- 多視角算圖還要比對兩兩之間的像素差異（`ImageChops.difference(...).getbbox()` 不可為 `None`）；完全相同代表相機沒動或模型被裁掉。
- 每個檔案的 bytes 與 sha256 必須與 manifest 一致。
- 部署前先跑 `bash tests/smoke_test.sh`；四項全過才回報成功；任一失敗保留原始錯誤，不要用 broad try/except 掩蓋。

## 交付宣告（非施工／非臨床）

- 房屋設計：交付視覺化方案、平面圖與剖面圖，非建築師簽證圖，不可施工；實際施工需當地建築師、結構、機電簽證與審查。
- 牙模 B 版：使用 BodyParts3D／DBCLS／CC BY-SA 2.1 JP，衍生須維持相同授權並署名；非臨床、非醫療器材，不用於診斷或手術規劃。
- 行銷文案、檔名、README 都不得暗示「可施工」或「臨床可用」。

## 常見錯誤（來自 RED 壓力測試）

| 現象 | 原因 | 修正 |
|---|---|---|
| `enum "FAST" not found` | 硬編碼 Boolean solver | 讀 `bl_rna.properties['solver'].enum_items` |
| `this type doesn't support IDProperties` | 硬編碼 `BLENDER_EEVEE_NEXT` | try/except 逐個試 engine |
| 服務綁 `0.0.0.0` 且提供 `/exec` | 求快、無驗證 | 只在 `127.0.0.1`，allowlist 參數 |
| 交付 `.blend` 但沒有 PNG / 驗證 | 「先交再說」 | 算圖 + manifest + 重新載入檢查 |
| 覆蓋到房屋場景 | 用 live Blender 連線直接改 | 背景進程 + factory-startup |
| MCP 指令 180s 逾時 | 把算圖/GLB/另存塞進單一 bridge 指令 | 拆成獨立 `bpy` 背景腳本 |
| `SKILL.md` 列了不存在的 scripts | 文件領先、實作落後 | 先補 scripts/tests，再跑 smoke_test |
| 引擎授權寫成 GPL-3.0 或直接略過 | 沒做比較 | 用上面表格，Blender 記 GPL-2.0-or-later |
| 造型參數直接進幾何 | 圖方便讓 LLM 改頂點 | allowlist 注入沙箱副本 + check_params |
| 四視角檔案大小／像素完全相同 | 相機沒更新，或 mm 尺度模型被預設 `clip_end=1000` 裁掉 | 每視角重設 location/rotation；`clip_end=max(100000, radius*20)`；用像素 diff 比對 |
| 兩個部署程序搶同一 unit/port | 平行部署沒先檢查既有服務 | 部署前 `systemctl --user status self-hosted-3d.service` 與 `ss -ltnp | grep 8765`；只保留 `/workspace/3d-native` 一份 |

## 紅線 — 停下來

- 呼叫 `generate_3d`、Tripo、Meshy、Hyper3D、Frame3D、Adobe 或任何外部 3D API。
- 用 Docker 包裝服務、接金流、把 token 寫進 remote URL 或設定檔。
- 「時間不夠先跳過測試」：`writing-skills` 原文 ⇒ "No time to test" | "Deploying untested skill wastes more time fixing it later."。本技能自己也必須先跑 `tests/smoke_test.sh`。
- `audit-skill` 尚未產出 verdict 就安裝/更新技能。
- 把房屋視覺方案說成可施工，或把牙模說成臨床／醫療器材。
- 連線修改使用者 live scene、綁 `0.0.0.0`、提供 `/exec`、讓 LLM 直接改幾何。
- 未先檢查就覆寫既有的 `self-hosted-3d.service` 或重複佔用 port `8765`。
