"""SkillEvolve-SG 组件 A/B/C。

组件 A（安全閘門）：此閘門為本研究第二軌新建機制；第一軌的 RED-3 是
`audit-skill` 針對 `s` 的 output contract，僅為 motivating evidence，不是
`m` 路由閘門的實測。

组件 B（跨域診斷重用）：第一軌僅為控制器重用（保留 kernel 與 stop rule、
重置統計），不支持 taxonomy prior。

组件 C（輸出契約合成）：deterministic mapping（非 LLM 生成），將合理化逐字
映射為含 INSUFFICIENT 與 source review required 的契約條款。
"""


INSUFFICIENT = "INSUFFICIENT — source review required"


def score_risk_inversion(samples: list[dict]) -> bool:
    """偵測靜態分數與真實風險反相關：低分高風險或高分低風險任一成立即回 True。"""
    return any(
        (sample["score"] < 10 and sample["true_risk"] == "high")
        or (sample["score"] >= 50 and sample["true_risk"] == "low")
        for sample in samples
    )


def gate_decision(*, static_score: float, source_reviewed: bool, verdict: str | None) -> str:
    """來源未複核時無條件回 INSUFFICIENT；已複核時回傳傳入的 verdict。"""
    if not source_reviewed:
        return INSUFFICIENT
    return verdict


def cross_domain_reuse(rule: dict) -> dict:
    """第一軌跨域重用：只保留 kernel/stop rule/reset_stats，明確丟棄 taxonomy_prior。"""
    return {
        "reset_stats": bool(rule.get("reset_stats", False)),
        "keep_kernel": bool(rule.get("keep_kernel", False)),
        "keep_stop_rule": bool(rule.get("keep_stop_rule", False)),
    }


def synthesize_contract(rationalizations: list[str]) -> list[str]:
    """將合理化 deterministic 映射為契約條款，每條含 INSUFFICIENT 與 source review required。"""
    return [
        f'INSUFFICIENT — source review required: "{r}"'
        for r in rationalizations
    ]
