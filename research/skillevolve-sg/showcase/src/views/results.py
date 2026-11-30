"""正負結果並列視圖：hop efficiency 與 transfer，不合併成單一 gain。"""

from __future__ import annotations

import streamlit as st

from ..data import mean_std

# honest_note 從 JSON 讀，不在此硬編數字；這些 key 僅用於定位警示文字。
HOP_KEY = "hop_efficiency"
TRANS_KEY = "transfer_distill"


def _agg_rows(agg: dict) -> list[dict]:
    rows = []
    for arm in ("ahme", "fixed_s"):
        a = (agg or {}).get(arm) or {}
        rows.append(
            {
                "臂": arm,
                "final_U": mean_std(a.get("final_U")),
                "K_target": mean_std(a.get("K_target")),
                "hops": mean_std(a.get("hops")),
                "J": mean_std(a.get("J")),
                "cost": mean_std(a.get("cost")),
            }
        )
    return rows


def _render_block(name: str, exp: dict, saving_key: str, label: str) -> None:
    st.subheader(name)
    if not exp:
        st.warning(f"{name} 缺漏（MISSING）。")
        return

    st.caption(exp.get("disclaimer") or "")
    st.dataframe(_agg_rows(exp.get("aggregate") or {}), width="stretch")

    verdict = exp.get("verdict") or {}
    saving = verdict.get(saving_key)
    c1, c2 = st.columns(2)
    c1.metric(
        label, f"{saving:+.3f}" if isinstance(saving, (int, float)) else "MISSING"
    )
    c2.metric("AHME 節省 hops？", str(verdict.get("ahme_saved_hops", "MISSING")))

    note = verdict.get("honest_note")
    if note:
        (st.error if saving_key.startswith("K_D") else st.warning)(note)


def render_results(data: dict) -> None:
    exps = data.get("exp") or {}
    _render_block(
        "A · hop efficiency（混合結果）",
        exps.get(HOP_KEY) or {},
        "K_target_saved_by_ahme",
        "K_target 節省",
    )
    _render_block(
        "B · cross-domain transfer（弱 baseline 警告）",
        exps.get(TRANS_KEY) or {},
        "K_D_saved_by_ahme",
        "K_D 節省",
    )

    real = (exps.get(TRANS_KEY) or {}).get("real_anchor") or {}
    if real:
        st.subheader("transfer 的 REAL anchor（offline replay）")
        st.json(real)

    st.caption("兩組結果並列，不合併；負結果與弱 baseline 警告如實揭示。")
