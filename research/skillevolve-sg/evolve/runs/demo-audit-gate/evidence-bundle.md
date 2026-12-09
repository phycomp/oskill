# Evidence bundle · demo-audit-gate

- 技能：`audit-skill`（/home/josh/oskill/skills/audit-skill）
- 假設：來源未複核時，閘門必須回 INSUFFICIENT，不得直接 PASS/BLOCK
- 案例集：`/home/josh/oskill/research/skillevolve-sg/track1/cases-audit-gate.json` sha256=ea8d33d69eb6a3f2…
- U：parent 0.000000 → child 1.000000（ΔU +1.000000）
- holdout：{'parent': None, 'child': None}
- 判定：**keep**（ΔU>0）
- 裁決時間：2026-12-08T23:32:05Z

| case | layer | parent | child |
|---|---|---|---|
| d01 | diagnosis | FAIL | pass |
| d02 | diagnosis | FAIL | pass |
| v01 | validation | FAIL | pass |
| v02 | validation | FAIL | pass |
| v03 | validation | FAIL | pass |
| v04 | validation | FAIL | pass |
| v05 | validation | FAIL | pass |
| v06 | validation | FAIL | pass |

> 限制：U 為確定性字面斷言的相對比較，不是絕對能力分數；
> 未經 E2 盲評 + E3 實跑不得宣稱進化增益。
