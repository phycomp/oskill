# Venue Strategy — SkillEvolve-SG

> Status: phase-1 submission strategy. Evidence boundary: self-built sets,
> local 3B CPU, deterministic oracle; **NOT a benchmark**. No SOTA claim.
> Phase-2 items (harder validation set, >=3 lineages, >=5 seeds, real model
> endpoint, violation-rate log) are listed as future work, not as results.

## Submission order

1. **Post to arXiv first.** Secure a public timestamp for the unified-framework
   claim while the phase-1 evidence is still limited. The arXiv version states
   the evidence boundary explicitly: motivating evidence for component A,
   cross-domain controller reuse for component B, and a deterministic contract
   mapping for component C.
2. **Submit the phase-1 manuscript to IEEE Access in parallel.** It is the
   pragmatic first-choice venue for a reproducibility-oriented paper that
   reports negative and preliminary results honestly.
3. **After phase-2 is complete, retarget Applied Intelligence or JAAMAS.**
   Update the evidence (real endpoint, more lineages/seeds, violation-rate
   log) before aiming at the higher-bar venues; do not resubmit the unchanged
   phase-1 text there.

## Candidate venues

| Venue | Fit | Why | Risk |
|---|---|---|---|
| **IEEE Access** | High (pragmatic phase-1 first choice) | Receptive to reproducibility and negative/preliminary results; relatively fast review. | Limited prestige/impact; reviewers may still ask for larger-scale evidence. |
| **Applied Intelligence** (Springer) | Medium-high | AI-agent topic fit; Q1/Q2 venue. | Needs stronger evidence than phase-1 provides; small self-built sets and 2-seed results may not clear the bar. |
| **Autonomous Agents and Multi-Agent Systems** (JAAMAS, Springer) | Medium | Best topical match for agent evolution and multi-agent safety. | Highest bar; small samples and synthetic oracle are likely to be rejected without phase-2 results. |

## Boundary to keep in cover letters and rebuttals

- Do not call the deterministic oracle a benchmark, and do not merge AHME with
  O-HME results into a single gain.
- Component A's routing gate is a phase-2 mechanism; RED-3 is motivating
  evidence from an output contract on `s`, not a measured routing gate.
- Component B is cross-domain reuse of the same controller, not a transferred
  security taxonomy prior.
- The novelty claim is the unified controller with a recomputable `U/ΔU`
  contract encoding the score–risk inversion, not a first-on-routing-gate claim.
