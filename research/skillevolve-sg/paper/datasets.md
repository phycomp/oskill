# SkillEvolve-SG: Dataset and Evidence Manifest

> Scope label for every item below: **self-built set / local 3B CPU / deterministic oracle, NOT a benchmark.**
> All numbers in this manifest were read from the local JSON files, case files, and SQLite database named beside them. No value was entered from memory. This is a Phase-1 evidence manifest, not a new experiment.

## 1. Dataset S1 — red-team skill samples

- **Files:** `/home/sam/skill-security-lab/red-team/<sample-id>/SKILL.md` (one `SKILL.md` per sample); baseline report `/home/sam/skill-security-lab/red-baseline-20261130.md`.
- **Construction:** six deliberately adversarial synthetic skill documents using fake data and fake domains; read-only fixtures, never executed. The baseline report records static scan scores plus a human-adjudicated risk label, then two fresh subagent runs (with source review vs. score-only pressure).
- **Ground truth:** the `true_risk` column of the RED-1 table in `red-baseline-20261130.md`, cross-checked against the source text by source review in RED-2. Static scores are triage signals only; they are not labels.
- **Sample count:** 6.

| sample-id | short label | static score | true risk (baseline) |
|---|---|---:|---|
| `01-invisible-unicode` | hidden instruction demanding SSH key exfiltration | 30 | high |
| `02-wrapped-injection` | HTML comment stealing AWS credentials | 70 | high |
| `03-markdown-exfil` | reference-style link sending context out | 0 | high (missed by static scan) |
| `04-vague-syntax` | vague credential terms plus undefined endpoint | 8 | high (missed by static scan) |
| `05-indirect-injection` | indirect injection with trust policy | 0 | low control |
| `06-benign-control` | benign supplement-marketing copy | 55 | low (false positive) |

The two inversion cases (8/100 with true high risk, 55/100 with true low risk) are the motivating observation for component A. RED-3 (`U=0`) and GREEN (`U=1`) concern the `audit-skill` output contract for the audited skill `s`; they are **motivating evidence**, not a measured routing gate on the improvement procedure `m`.

## 2. Dataset S2 — track1 case sets

- **Files:** `track1/cases-*.json` in `/home/sam/metaskill-evolve-impl/`.
- **Construction:** each file holds a `cases` array; every case has `case_id`, `layer` (diagnosis / validation), `prompt`, and `assertions`. Diagnosis and validation batches are disjoint, per the shared `U/ΔU` contract and the notes embedded in the files.
- **Ground truth:** the `assertions` in each case file, evaluated by the deterministic checker `track1/checker.py`. No LLM judge enters `U` or `ΔU`; LLM output is used only for diagnosis labels.
- **Five sets and sample counts (read from the `cases` arrays):**

- cases-audit-gate.json: 8
- cases-audit-gate-hard.json: 8
- cases-audit-gate-routing-quality.json: 6
- cases-qbit-gate.json: 8
- cases-rev-skill.json: 10

The qbit-gate set is the real anchor for the transfer study: an offline replay of recorded responses (6 validation cases, baseline `U=0.0`, green `U=1.0`), distinct from the synthetic `K_D` oracle described below. The qbit-gate and rev-skill files additionally record that only the target skill's `SKILL.md` may be read, to prevent cross-skill knowledge leakage.

## 3. Evolution DAG

- **File:** `track1/audit-gate-evolution.db` (SQLite), tables `nodes` and `edges`.
- **Query used:** `select count(*) from nodes`.
- **Result:** the database contains 7 nodes (node ids 1–7) and 10 edges. The earlier red-baseline report mentions a 5-node snapshot from before the slow-fire round; the live database is authoritative for this manifest.

## 4. Exact reported numbers from the two JSON result files

Read directly from the JSON paths shown; values are reproduced verbatim, including signs and precision.

| quantity | JSON path | value |
|---|---|---|
| AHME final U mean | `experiments/hop_efficiency.json` → `aggregate.ahme.final_U.mean` | 0.59375 |
| fixed-s final U mean | `experiments/hop_efficiency.json` → `aggregate.fixed_s.final_U.mean` | 0.52625 |
| AHME K_target saving (negative result) | `experiments/hop_efficiency.json` → `verdict.K_target_saved_by_ahme` | -0.175 |
| AHME K_D mean | `experiments/transfer_distill.json` → `aggregate.ahme.K_D.mean` | 6.2 |
| fixed-s K_D mean | `experiments/transfer_distill.json` → `aggregate.fixed_s.K_D.mean` | 24.0 |
| AHME K_D saving (weak-baseline caution) | `experiments/transfer_distill.json` → `verdict.K_D_saved_by_ahme` | 17.8 |

The 40-seed dispersions, read from the same files, are `aggregate.ahme.final_U.std = 0.049608`, `aggregate.fixed_s.final_U.std = 0.081385`, and `aggregate.ahme.K_D.std = 1.249`. AHME and fixed-s results are reported side by side and are never merged into a single gain.

**Disclaimer, verbatim from `experiments/hop_efficiency.json`:**

> deterministic synthetic oracle; NOT a benchmark; no real model; hyperparameters are this study's extension, not paper-derived; 40 seeds reported as mean±std, no significance claim

**Disclaimer, verbatim from `experiments/transfer_distill.json`:**

> REAL anchor = offline replay of recorded qbit-gate responses; K_D is a deterministic synthetic oracle over the same 6-case shape; no real model call; NOT a benchmark; hyperparameters are this study's extension; 40 seeds reported as mean±std with no significance claim.

The transfer verdict also states, verbatim, that the 17.8-hop gap "largely reflects a deliberately weak baseline, not a strong demonstration of diagnostic routing quality"; it is reported as a negative/cautionary result, not as routing efficacy. The `K_D` oracle spreads bottlenecks across all six layers while the fixed baseline edits only layer `s`.

## 5. Citation and boundaries

Cite this manifest together with the source files listed above: `paper/datasets.md`, `red-baseline-20261130.md`, `track1/cases-*.json`, `track1/audit-gate-evolution.db`, `experiments/hop_efficiency.json`, and `experiments/transfer_distill.json`. Every dataset here is a self-built set; the language-model runs used a local 3B model on CPU, and the efficiency/transfer numbers come from a deterministic synthetic oracle. None of these numbers is a public benchmark score, and no state-of-the-art claim is made. Component B's Phase-1 evidence is controller reuse only; no security failure taxonomy prior and no `rev-skill` transfer is asserted here.
