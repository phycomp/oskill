"""證據紀律視圖：judge 不進度量、Phase 2 未執行、失敗留痕、scope label。"""

from __future__ import annotations

import streamlit as st


def _has_judge_contract(exp: dict) -> bool:
    """judge_role 記錄在 metric_contract 或 metrics 之下，任一處有值即視為已約定。"""
    for key in ("metric_contract", "metrics"):
        block = (exp or {}).get(key) or {}
        if isinstance(block, dict) and block.get("judge_role"):
            return True
    return False


def render_discipline(data: dict) -> None:
    exps = data.get("exp") or {}
    paper = data.get("paper") or {}
    errors = data.get("errors") or []

    dag = (exps.get("audit_gate_slow_fire") or {}).get("dag") or {}
    failure_recorded = (
        isinstance(dag, dict)
        and dag.get("in_archive") is False
        and isinstance(dag.get("delta_U"), (int, float))
        and dag["delta_U"] <= 0
    )

    checklist = [
        {
            "檢查項": "judge 不進 U/ΔU",
            "狀態": "PASS"
            if any(_has_judge_contract(e) for e in exps.values() if isinstance(e, dict))
            else "MISSING",
            "依據": "experiments/*.json 的 metric_contract/metrics.judge_role（只做診斷 tag）",
        },
        {
            "檢查項": "Phase 2 未執行不引用",
            "狀態": "PASS" if paper.get("has_phase2_roadmap") else "MISSING",
            "依據": "paper Phase-2 roadmap；設計 specified，結果未執行",
        },
        {
            "檢查項": "失敗留痕（ΔU≤0 不進 archive）",
            "狀態": "PASS" if failure_recorded else "MISSING",
            "依據": "audit-gate-slow-fire.json 的 dag：delta_U≤0 且 in_archive=false",
        },
        {
            "檢查項": "負結果並列（不調到好看）",
            "狀態": "PASS"
            if (exps.get("hop_efficiency") or {})
            .get("verdict", {})
            .get("K_target_saved_by_ahme")
            is not None
            else "MISSING",
            "依據": "hop_efficiency.json verdict：K_target_saved_by_ahme 如實呈現",
        },
        {
            "檢查項": "弱 baseline 警告",
            "狀態": "PASS"
            if "CAUTION"
            in str(
                (exps.get("transfer_distill") or {})
                .get("verdict", {})
                .get("honest_note", "")
            )
            else "MISSING",
            "依據": "transfer_distill.json verdict.honest_note",
        },
    ]
    st.subheader("證據紀律 checklist")
    st.dataframe(checklist, width="stretch")

    if paper.get("scope"):
        st.info(f"**Scope label：** {paper['scope']}")
    else:
        st.warning("Scope label 缺漏（MISSING）。")

    st.subheader("缺檔／不可讀（如實列出，不補造）")
    if errors:
        st.text("\n".join(f"• {e}" for e in errors))
    else:
        st.caption("無缺漏。")
