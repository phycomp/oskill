# evolve/ · 技能進化閉環機制

把 `evolv-router` 的 S0–S6 閉環落成可執行、可稽核的骨架，並重用
`track1/checker.py` 的確定性 U/ΔU 度量合約。**本目錄只產生候選與證據，不自動改技能。**

## 設計原則

| 原則 | 落實 |
|---|---|
| U/ΔU 只由確定性 checker 計算 | `score` 呼叫 `track1/checker.py`；LLM judge 只出診斷標籤 |
| 一輪一個假設 | `hypothesize` 寫入後不可覆寫，`decide` 前必須存在 |
| holdout 否決權 | holdout 層任一倒退 → 一律 revert，即使 dev ΔU>0 |
| 棘輪（keep-revert） | ΔU>0 → keep；ΔU=0 → 只有 child 更短才 keep；ΔU<0 → revert |
| 修改技能前必過 gate | `apply` 需 verdict=keep + audit report 含 APPROVE + `--yes`，且先備份 |
| 證據誠實 | `trace.jsonl` 的 `gain` 恆為 null，除非另有 E2 盲評 + E3 實跑 |

## 閉環對應

| 階段 | 指令 | 產物 |
|---|---|---|
| S0 定錨 | `evolve.py init --name … --skill … --cases …` | `runs/<name>/spec.json`、parent 快照＋manifest |
| S1 基線 | `evolve.py score --arm parent --responses …` | `scores.json`（parent U） |
| S2 假設 | `evolve.py hypothesize --text …` | spec.hypothesis（單一） |
| S3 驗證 | 候選檔放 `child/`、`evolve.py score --arm child --responses …` | `scores.json`（child U） |
| S4 裁決 | `evolve.py decide` | `tally.json`、`results.tsv`、`trace.jsonl` |
| S6 證據 | `evolve.py report [--publish]` | `evidence-bundle.md`（可發布為 proposal） |
| 套用 | `evolve.py apply --audit-report … --yes` | 備份後以 child 取代技能目錄 |

## 角色分工（人與代理）

1. **代理**：讀失敗案例、提出單一假設、生成 parent/child 兩臂回應（固定案例集、不改案例）。
2. **checker**：只算 U/ΔU，不產生文字。
3. **棘輪**：`decide` 機械裁決；人可在 `results.tsv` note 覆寫但必須寫理由與證據。
4. **人**：審閱 evidence bundle；`apply` 前需 audit gate 的 APPROVE 與明確同意。

## 與 MES 的關係

- `trace.jsonl` 對應 MES 的 h（history）：每輪一筆 outcome，`gain` 恆 null 直到有 E2+E3。
- `runs/<name>/` 對應分支狀態；需要分支／inspiration 檢索時接 `mes_dag.py`。
- 慢循環（m 進化）仍走 `slow_loop.py`，本目錄不重複其實作。

## 範例（replay 既有 track-1 錄音）

```bash
cd ~/oskill/research/skillevolve-sg
python3 evolve/evolve.py init --name demo-audit-gate --skill ~/.opencode/skills/audit-skill \
    --cases track1/cases-audit-gate.json
python3 evolve/evolve.py hypothesize --run demo-audit-gate --text "來源未複核時無條件回 INSUFFICIENT"
python3 evolve/evolve.py score --run demo-audit-gate --arm parent --responses track1/responses-audit-gate-red.jsonl
python3 evolve/evolve.py score --run demo-audit-gate --arm child  --responses track1/responses-audit-gate-green.jsonl
python3 evolve/evolve.py decide --run demo-audit-gate
python3 evolve/evolve.py report --run demo-audit-gate
```

## 測試

```bash
cd ~/oskill/research/skillevolve-sg
python3 -m unittest discover -s evolve/tests -v
```

## 限制

- U 是字面／正則斷言的相對比較，不是絕對能力分數。
- 無 E2 盲評（多評委、去識別）與 E3 真機驗證時，只能宣稱「機制可跑、裁決可重算」。
- `apply` 是唯一會改技能位元組的指令；預設 dry-run，且必須有 audit APPROVE。
