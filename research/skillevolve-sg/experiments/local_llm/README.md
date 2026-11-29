# 類別 B · 本機真實模型 2×2（自建驗證集）

> **不是 benchmark 結果。** 用自建 12 題 deterministic 集 + 本機 Ollama `qwen2.5:3b`（CPU），強健度與論文 frozen Gemma-4 31B 不同，不可比較 Table 1 數字。

## 目前狀態（2026-11-28）

| 項目 | 狀態 |
|---|---|
| 自建資料集 | 完成（`dataset.json`，3 層 × 4 題，精確比對） |
| Ollama HTTP client | 完成（`ollama_client.py`，標準庫 `urllib`） |
| 確定性評分器 | 完成（`runner.py`， judge 不進 U／ΔU） |
| 2×2 實驗腳本 | 完成（`run_factorial.py`，4 格 × seeds，mean ± std） |
| Dry-run | 通過：`python3 run_factorial.py --dry-run --seeds 2 --steps 1` |
| 模型 | `qwen2.5:3b` 已下載（1.9 GB），`ollama list` 可見 |
| **真實生成** | **已驗證可用（2026-11-28）**：`llama-server` 存在、`ldd` 無缺檔，`/api/generate` 兩次皆回放預期 "OK"；暖機後單次約 1.2 s |
| 真實數字 | 已產出 `factorial-2x2-local.json`：四格 U=1.000±0.000；僅 A 的 ΔU=+0.083±0.118（單一 seed 造成），屬觸頂負結果，詳見下節 |

### 先前阻塞與解除經過（誠實記錄）

2026-11-27 端點曾回：

```
Error: 500 Internal Server Error: error starting llama-server: llama-server binary not found
(checked: /usr/local/lib/ollama/llama-server, ...).
```

當時 sudo 搜尋回報沒有執行檔，依 AGENTS.md 硬規則 3 先跑 `audit-skill` 再談修復。2026-11-28 重新檢查發現 `/usr/local/lib/ollama/llama-server` **已存在**（15,096 bytes，root:root 755，ELF 可執行，`ldd` 無 `not found`），且真實生成成功；因此**沒有執行任何安裝**，也就沒有 root／systemd 變更。官方 `install.sh` 的審計報告：`~/skill-reports/ollama-install-20261128-081308.md`，判決 `CAUTION` / Medium（58 項 High 全數分診為安裝器典型行為或誤報；殘留風險是 tarball 無 sha256 pin）。判決完成但**未據以安裝**。

## 操作化差異（如實揭露）

| 旋鈕 | 本實驗 | 論文 |
|---|---|---|
| `cross_branch` | 提議時可否借用其它分支的失敗 trace | 跨分支 inspiration sharing |
| `k_max` | 每次提議最多借幾條 trace（1 vs 3） | child budget 上限 |

2×2 仍把兩個旋鈕分開（A/B/C/D 同 `design-2x2.json`），但 `k_max` 語意不同，**結果只做機制對照，不對照論文數值**。

## 跑法

```bash
cd /home/sam/metaskill-evolve-impl/experiments/local_llm
python3 run_factorial.py --dry-run --seeds 2 --steps 1   # 驗證流程，數字不是資料
python3 run_factorial.py --seeds 2 --steps 2             # runtime 已驗證可用；輸出真實數字
```

輸出：`factorial-2x2-dryrun.json` / `factorial-2x2-local.json`。後者附 `status`、`warning`、每格 mean ± std 與每輪 trace。

## 判讀規則

- 只看 `final_U_mean`與 `delta_U_mean`，並把 std 一起報；2 seeds 只是示意，不是統計結論。
- **集的實際使用範圍**：12 題中有 4 題（`a03`、`s03`、`r02`、`r04`）未進入 training／validation split（split 只有 2 train + 6 validation）。因此 U 是 6 題驗證集通過率，不是 12 題；這 4 題既非 held-out 也未計分，如實揭露，避免誤讀為「12 題集上的結果」。
- **真實結果（2026-11-28）**：A/B/C/D 四格 final U 全 1.000±0.000，ΔU 分別 +0.083±0.118 / 0 / 0 / 0；8 run 中 7 run 的 parent U 已 1.000。兩步內只有單一 lineage，最多借 1 條 trace，因此 `k_max` 1 vs 3 與 cross 開／關在實際借用上等價——四格沒有鑑別力，不可據以宣稱任何旋鈕效果。完整判讀見 `paper/draft.md` §3.1。
- 對照 `C→D` 與 `A→B` 才是單旋鈕；`C→B` 是論文原對照，混合兩旋鈕，不可歸因。
- 任何數字都要標「self-built set / 3B CPU」，不得寫成「復現 benchmark」。
