# 2×2 對照設計

## 為什麼

論文把 Single-Level 與 Ours 的差距歸給 meta-skill adaptation，但 Single-Level 對照同時動了兩個旋鈕：`K_max` 上限設為 1、關掉 cross-branch sharing。三個獨立外部來源（alphaXiv／Pith／DeepRead）各自指出歸因不乾淨。

## 設計

| 條件 | cross-branch | K_max | 用途 |
|---|---|---|---|
| A | 開 | 1 | 預算受限、保留分享 |
| B | 開 | 正常 | 相對 A 只動 `K_max`（cross 開） |
| C | 關 | 1 | 論文的 Single-Level（兩個都動；本設計的基準格） |
| D | 關 | 正常 | 相對 C 只動 `K_max`（cross 關） |

對照（每個對照只動一個旋鈕）：
- `K_max` 效應：A → B（cross 開時）、C → D（cross 關時）
- cross-branch 效應：A vs C（`K_max`=1 時）、B vs D（`K_max`=正常時）
- C vs B → 論文原對照，**混合兩個旋鈕，不可據以歸因**

> **Errata（2026-11-30）**：本檔與 `design-2x2.json` 舊版把 A→B 與 C→D 標成「隔離 cross-branch」，這是 Phase-1 標註錯誤：兩者都固定 cross 狀態、只改 `K_max`，隔離的是 `K_max`。更正後不影響任何結果——`results` 本來就因無 API key 而留空，現在仍是空的。

`design-2x2.json` 由 `factorial_2x2.py` 產生。目前 `results` 是空的：環境無模型 API key，數字如實留空，不編造。

## metric 合約（兩軌共用）

- U = 固定、分層抽樣 validation 案例的通過率（deterministic checker）
- ΔU = child 減 parent 在同一組案例的通過率差
- LLM judge 只出診斷標籤，不進 U／ΔU

## 跑法

```bash
cd /home/sam/oskill/research/skillevolve-sg
python3 experiments/factorial_2x2.py
python3 -m unittest discover -s tests
```
