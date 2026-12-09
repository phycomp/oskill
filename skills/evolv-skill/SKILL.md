---
name: evolv-skill
description: >
  Use when 執行技能進化（E0 體檢、E1 讀評、E2 實跑盲評、E3 真機驗證）、
  keep/revert 棘輪、holdout 測試集操作，或 envprof-evolve G4 體檢排序時。
  規則來源 darwin-skill，本技能只做 L1 執行，不自創 rubric。
version: "1.0.0"
---

# Evolv-Skill — 進化執行件（L1）

> 2026-12-09 補缺：本技能先前僅被 `evolv-router`/`envprof-evolve` 引用但實體缺失，今建立為薄執行層。入口：`skill-gvnor`（治理裁決）或 `evolv-router`（進化目標）→ 本技能 → `darwin-skill` 規則/腳本。

## 執行程序

1. **E0 體檢（零 token）**：`python3 ~/.agents/skills/darwin-skill/scripts/darwin.py check --json --top 40 <paths...>`，產出排序表。
2. **E1 讀評**：依 darwin 9 維 rubric 讀 SKILL.md 找毛病（只診斷，不決定保留）。
3. **E2 實跑**：目標技能測試集（dev/holdout 分開，格式見 envprof-evolve G3）跑 baseline vs with-skill，盲評產出；keep/revert 至少需 E2。
4. **E3 真機**：操作真實系統的技能必須在真實環境驗證，否則報告標「未在真實環境驗證」。
5. **棘輪寫回**：增益寫入目標技能目錄 `results.tsv`；無 E2/E3 證據 gain 恆 null，不宣稱進化增益（與 envprof-evolve δ2 一致）。
6. 涉及改技能位元組 → 回 `skill-gvnor` 入口走 `rev-skill` Gate 0–6＋`audit-skill` 把關。

## 邊界

- 不自訂 rubric/E 等級定義（SSOT：`darwin-skill`）。
- 不直接對外 push；push 經 `push-router` 閘門。
