# 2×2 對照設計

## 為什麼

論文把 Single-Level 與 Ours 的差距歸給 meta-skill adaptation，但 Single-Level 對照同時動了兩個旋鈕：`K_max` 上限設為 1、關掉 cross-branch sharing。三個獨立外部來源（alphaXiv／Pith／DeepRead）各自指出歸因不乾淨。

## 設計

| 條件 | cross-branch | K_max | 用途 |
|---|---|---|---|
| A | 開 | 1 | 預算受限、保留分享 |
| B | 開 | 正常 | 只動 K_max（cross 開） |
| C | 關 | 1 | 論文的 Single-Level（兩個都動） |
| D | 關 | 正常 | 只動 cross-branch |

對照：
- C vs D → 在低預算下隔離 cross-branch
- A vs B → 在全預算下隔離 cross-branch
- C vs B → 論文原對照，**混合兩個旋鈕，不可據以歸因**

`design-2x2.json` 由 `factorial_2x2.py` 產生。目前 `results` 是空的：環境無模型 API key，數字如實留空，不編造。

## metric 合約（兩軌共用）

- U = 固定、分層抽樣 validation 案例的通過率（deterministic checker）
- ΔU = child 減 parent 在同一組案例的通過率差
- LLM judge 只出診斷標籤，不進 U／ΔU

## 跑法

```bash
cd /home/sam/metaskill-evolve-impl
python3 experiments/factorial_2x2.py
python3 -m unittest discover -s tests
```
