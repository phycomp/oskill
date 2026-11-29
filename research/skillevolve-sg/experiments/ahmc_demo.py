#!/usr/bin/env python3
"""AHME / O-HME 數學公式演示工具（純 Python 標準庫，零安裝）。

把設計文件 2026-11-28-adaptive-hop-evolution-design.md 的公式 (1)–(16)
與 2026-11-28-dgm-comparison-and-ohme-design.md 的公式 (17)–(23)
逐條實作成可調參的 deterministic mock，並輸出：
  1. 終端機對照表（O-HME vs AHME vs 固定政策 π₀）
  2. experiments/ahmc_demo.json
  3. experiments/ahmc_demo.html（自含 SVG，無外部 CDN）

重要：mock 的層級效果是「我們為測試台建構的語義」，不是論文事實。
任何真實模型數字都不在本工具內；本工具只驗證機制與公式對應。
O-HME 在此只是「archive 共享統計 + 層級新穎度 bonus」的最小具體化，
不是完整的 (17)–(23) harness（缺少從 archive 父代狀態繼續編輯）。
"""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Callable

LAYERS = ("s", "ψ", "σ", "α", "π", "ε")


@dataclass(frozen=True)
class Scenario:
    """同一控制器的不同情境：只換層語義、依賴樹、案例配置。"""

    key: str
    name: str
    layer_names: dict[str, str]
    children: dict[str, tuple[str, ...]]
    needs: dict[str, int]
    allocation: dict[str, int]


# 以下依賴樹與案例配置都是「我們為測試台建構的語義」，不是論文事實。
# 六層角色保持不變，只替換每個領域的具體含義 → 公式 (15) 的移轉測試。
SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        key="video", name="自然語言 → 影片（迭代至規格）",
        layer_names={
            "s": "影片成品", "ψ": "規格斷言", "σ": "失敗渲染回收",
            "α": "迭代幅度", "π": "子系統路由", "ε": "規格收斂判據",
        },
        children={"π": ("ψ", "σ", "α"), "σ": ("s",), "ψ": ("s",),
                  "α": (), "ε": (), "s": ()},
        needs={"s": 1, "ψ": 1, "σ": 2, "α": 1, "π": 1, "ε": 1},
        allocation={"s": 3, "ψ": 4, "σ": 3, "α": 2, "π": 4, "ε": 2},
    ),
    Scenario(
        key="3d", name="3D 建模（強度／材質／空間收斂）",
        layer_names={
            "s": "網格成品", "ψ": "幾何有效性", "σ": "失敗模擬回收",
            "α": "細分／步長", "π": "參數路由", "ε": "誤差容差",
        },
        children={"π": ("ψ", "σ", "α"), "ψ": ("s",), "α": ("s",),
                  "σ": (), "ε": (), "s": ()},
        needs={"s": 1, "ψ": 2, "σ": 1, "α": 2, "π": 1, "ε": 1},
        allocation={"s": 3, "ψ": 3, "σ": 2, "α": 4, "π": 4, "ε": 2},
    ),
    Scenario(
        key="daily", name="個人 profile → 自主完成日常 task",
        layer_names={
            "s": "任務執行結果", "ψ": "工具／權限可用性", "σ": "失敗工具呼叫回收",
            "α": "自主程度", "π": "工具與步驟路由", "ε": "完成判據",
        },
        children={"π": ("ψ", "σ", "α"), "ψ": ("s",), "σ": ("s",),
                  "α": ("s",), "ε": (), "s": ()},
        needs={"s": 1, "ψ": 1, "σ": 2, "α": 1, "π": 1, "ε": 1},
        allocation={"s": 2, "ψ": 3, "σ": 4, "α": 3, "π": 4, "ε": 2},
    ),
)


@dataclass
class Config:
    """公式中的超參數；數值由使用者調，工具不宣稱論文推導來源。"""

    beta: float = 1.2            # (10) 探索係數
    lam: float = 0.05            # (12a) 每跳機會成本
    w0: float = 0.25             # (7) 非診斷層的先驗權重
    eps: float = 1e-6            # (5) 防止除以 0
    eps_U: float = 0.02          # (12b) 觸頂容差
    gamma: float = 1.0           # (6) 折扣因子
    budget: int = 12             # (12c) B
    cost_limit: float = 100.0    # (6) C
    p_diag: float = 0.8          # 診斷標籤等於真正瓶頸的機率
    h0: float = 3.0              # (13)
    h_min: int = 1
    h_max: int = 6
    target_delta: float = 0.05   # (15) 目標容忍 δ
    warmup: int = 6              # (12a) UCB 尚無樣本前不套用 V≤λ
    prior_bonus: float = 1.0     # (7) 先驗直接進 (10) 決策分數（演示工具的具體化）
    archive_generations: int = 3  # O-HME：每個 seed 跑幾個 generation（分支）
    novelty_bonus: float = 0.5   # (17) 層級新穎度進 (10) 路由器（演示工具具體化）
    eta4: float = 0.5            # (18) 新穎度在前沿分數的權重（未校準）
    temperature: float = 1.0     # (18) softmax 溫度（未校準）
    seeds: int = 40


@dataclass
class ArmStats:
    """(8)(9) 每層的樣本數與經驗均值。"""

    n: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in LAYERS})
    mu: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in LAYERS})


# ---------- 公式一一對應 ----------

def formula_1(state: dict[str, int], layer: str) -> dict[str, int]:
    """(1) b_{t+1} = 𝒯_ℓ(b_t ; τ_t)：一跳只編輯一層。"""
    nxt = dict(state)
    nxt[layer] += 1
    return nxt


def ancestors(layer: str, children: dict[str, tuple[str, ...]]) -> list[str]:
    out: list[str] = []
    for parent, kids in children.items():
        if layer in kids:
            out.append(parent)
            out.extend(ancestors(parent, children))
    return out


def formula_2(fixed: dict[str, int], scenario: Scenario) -> float:
    """(2) U(b) = (1/|V|) Σ 1[checker=1]；resolved 層的上下游案例都過。"""
    resolved = {k for k in LAYERS if fixed.get(k, 0) >= scenario.needs[k]}
    passed = 0
    for layer, count in scenario.allocation.items():
        if layer in resolved or any(p in resolved for p in ancestors(layer, scenario.children)):
            passed += count
    return passed / sum(scenario.allocation.values())


def formula_3(u_before: float, u_after: float) -> float:
    """(3) ΔU_t = U(b_{t+1}) − U(b_t)。"""
    return u_after - u_before


def formula_4(u: float) -> float:
    """(4) H_t = 1 − U(b_t)。"""
    return 1.0 - u


def formula_5(delta_u: float, u: float, eps: float) -> float:
    """(5) ρ_t = ΔU_t / (H_t + ε)。觸頂時自然趋近 0。"""
    return delta_u / (formula_4(u) + eps)


def formula_6_objective(rewards: list[float], gamma: float) -> float:
    """(6) J(π) = E Σ γ^t ρ_t（此處為單次 realized 值）。"""
    return sum((gamma ** t) * r for t, r in enumerate(rewards))


def formula_7(diagnosis: str, layer: str, w0: float) -> float:
    """(7) w(d,ℓ) = 1 若 d=ℓ；否則 w0。"""
    return 1.0 if diagnosis == layer else w0


def formula_8_9(stats: ArmStats, diagnosis: str, rho: float, cfg: Config) -> None:
    """(8)(9) 加權更新 n_ℓ 與 μ̂_ℓ。"""
    for layer in LAYERS:
        w = formula_7(diagnosis, layer, cfg.w0)
        if w == 0:
            continue
        stats.n[layer] += w
        old = stats.mu[layer]
        stats.mu[layer] = old + (w / stats.n[layer]) * (rho - old)


def ucb(stats: ArmStats, t: int, cfg: Config) -> tuple[str, dict[str, float]]:
    """(10) ℓ_t = argmax[μ̂_ℓ + β√(2 ln(t+1)/(n_ℓ+1))]。"""
    scores = {
        layer: stats.mu[layer]
        + cfg.beta * math.sqrt(2 * math.log(t + 1) / (stats.n[layer] + 1))
        for layer in LAYERS
    }
    return max(LAYERS, key=lambda k: scores[k]), scores


def formula_11(scores: dict[str, float]) -> float:
    """(11) V_t = max_ℓ UCB_ℓ。"""
    return max(scores.values())


def formula_12(u: float, t: int, v: float, cost: float, cfg: Config) -> str:
    """(12) 停止規則；回傳停止原因供審計。"""
    if t >= cfg.warmup and v <= cfg.lam:
        return "V<=λ"
    if u >= 1.0 - cfg.eps_U:
        return "U 觸頂"
    if t >= cfg.budget or cost >= cfg.cost_limit:
        return "預算耗盡"
    return ""


def formula_13(v: float, cfg: Config) -> int:
    """(13) h_t = clip(ceil(h₀/(1+V_t)), h_min, h_max)。"""
    return max(cfg.h_min, min(cfg.h_max, math.ceil(cfg.h0 / (1.0 + v))))


def formula_14(u: float, p_hat: float, n_selected: int, eta=(1.0, 0.5, 0.25)) -> float:
    """(14) F(b) = η₁U + η₂P̂_h + η₃N（保留給分支選擇）。"""
    return eta[0] * u + eta[1] * p_hat + eta[2] * (1.0 / (1.0 + n_selected))


def formula_15(trajectory: list[float], u_star: float, delta: float) -> int:
    """(15) K_D(δ) = min{B : U_D(b_B) ≥ U*_D − δ}。"""
    for hop, u in enumerate(trajectory):
        if hop == 0:  # trajectory[0] 是初始狀態，不算一跳
            continue
        if u >= u_star - delta:
            return hop
    return len(trajectory)


def formula_16(cards_added: int, cards_missing: int, eps: float) -> float:
    """(16) ρ^distill = 新增且通過核對的卡數 / (尚缺卡數 + ε)。"""
    return cards_added / (cards_missing + eps)


# ---------- O-HME：DGM 的 archive 機制，公式 (17)–(23) ----------

def formula_17_jaccard(trace_a, trace_b) -> float:
    """(17) Δ_i = min_{j≠i}(1 − |τ_i∩τ_j|/|τ_i∪τ_j|)；此處回傳單對 Jaccard 距離。"""
    a, b = set(trace_a), set(trace_b)
    union = a | b
    return 1.0 - len(a & b) / len(union) if union else 0.0


def formula_18_score(u: float, p_hat: float, n_selected: int, novelty: float,
                     eta=(1.0, 0.5, 0.25, 0.5), temperature: float = 1.0) -> float:
    """(18) softmax[(η₁U+η₂P̂+η₃N+η₄Δ)/T] 的 logit；η₄=0 退化成 AHME (14)。"""
    return (eta[0] * u + eta[1] * p_hat + eta[2] / (1 + n_selected)
            + eta[3] * novelty) / temperature


def layer_novelty(archive_traces: list[list[str]], layer: str) -> float:
    """(17) 的層級簡化：archive 中尚未用過的層新穎度=1，用過越多越低。"""
    if not archive_traces:
        return 1.0
    used = sum(1 for trace in archive_traces if layer in trace)
    return 1.0 - used / len(archive_traces)


def formula_22_diversity(traces: list[list[str]]) -> float:
    """(22) Diversity(A_T) = 平均成對 Jaccard 距離；空 archive 回傳 0。"""
    if len(traces) < 2:
        return 0.0
    pairs = [formula_17_jaccard(a, b) for i, a in enumerate(traces)
             for b in traces[i + 1:]]
    return sum(pairs) / len(pairs)


def formula_23_gate(selectable: bool, lost_editable: bool, metric_hacking: bool) -> bool:
    """(23) 失去可編輯能力或操弄評測指標者 selectable=False（此處只做布林宣告）。"""
    return bool(selectable) and not lost_editable and not metric_hacking


# ---------- deterministic mock ----------

def true_bottleneck(fixed: dict[str, int], scenario: Scenario) -> str:
    """真正瓶頸 = 子樹內尚未通過案例最多、且還需編輯次數少的層。"""
    resolved = {k for k in LAYERS if fixed.get(k, 0) >= scenario.needs[k]}

    def weight(layer: str) -> float:
        subtree = [layer]
        todo = [layer]
        while todo:
            for kid in scenario.children[todo.pop()]:
                if kid not in subtree:
                    subtree.append(kid)
                    todo.append(kid)
        pending = sum(scenario.allocation[k] for k in subtree)
        remaining = max(1, scenario.needs[layer] - fixed.get(layer, 0))
        return pending / remaining

    candidates = [k for k in LAYERS if k not in resolved]
    if not candidates:
        return "s"
    return max(candidates, key=weight)


def observed_diagnosis(d_star: str, rng: random.Random, cfg: Config) -> str:
    """synthetic oracle：以 p 說實話，其餘均勻隨機層。"""
    if rng.random() < cfg.p_diag:
        return d_star
    return rng.choice(LAYERS)


def run_policy(
    policy: Callable[[int, ArmStats, str, dict[str, int], Config], str],
    scenario: Scenario,
    cfg: Config,
    rng: random.Random,
    use_stats: bool,
    stats: ArmStats | None = None,
) -> dict:
    """跑單一 lineage。傳入 stats 即為 O-HME 的 archive 共享統計 (19)(20)。"""
    fixed: dict[str, int] = {k: 0 for k in LAYERS}
    stats = stats if stats is not None else ArmStats()
    used_layers: list[str] = []
    u = formula_2(fixed, scenario)
    trajectory = [u]
    rewards: list[float] = []
    trace: list[dict] = []
    cost = 0.0
    stop_reason = ""

    for t in range(cfg.budget):
        d_star = true_bottleneck(fixed, scenario)
        d_t = observed_diagnosis(d_star, rng, cfg)
        layer = policy(t, stats, d_t, fixed, cfg)
        used_layers.append(layer)
        before = u
        fixed = formula_1(fixed, layer)          # (1)
        u = formula_2(fixed, scenario)           # (2)
        du = formula_3(before, u)                # (3)
        rho = formula_5(du, before, cfg.eps)     # (5)
        rewards.append(rho)
        cost += 1.0 if layer == "s" else 1.5

        if use_stats:
            formula_8_9(stats, d_t, rho, cfg)    # (8)(9)
        _, scores = ucb(stats, t + 1, cfg)       # (10)
        v = formula_11(scores)                   # (11)
        horizon = formula_13(v, cfg)             # (13)
        trajectory.append(u)
        trace.append({
            "hop": t + 1, "layer": layer, "d_star": d_star, "d_t": d_t,
            "U": round(u, 6), "delta_U": round(du, 6), "rho": round(rho, 6),
            "V": round(v, 6), "h_t": horizon, "cost": cost,
        })
        stop_reason = formula_12(u, t + 1, v, cost, cfg)  # (12)
        if stop_reason:
            break

    return {
        "U": round(u, 6),
        "hops": len(trace),
        "J": round(formula_6_objective(rewards, cfg.gamma), 6),  # (6)
        "K_target": formula_15(trajectory, 1.0, cfg.target_delta),  # (15)
        "stop_reason": stop_reason or "未停止",
        "trajectory": [round(x, 6) for x in trajectory],
        "trace": trace,
        "n": {k: round(v, 3) for k, v in stats.n.items()},
        "mu": {k: round(v, 3) for k, v in stats.mu.items()},
        "used_layers": used_layers,
    }


def policy_ahme(t: int, stats: ArmStats, d_t: str, fixed: dict[str, int], cfg: Config) -> str:
    """(10) UCB 選層；(7) 的診斷先驗同時進決策分數（演示工具的具體化）。"""
    step = max(1, t)
    scores = {
        layer: stats.mu[layer]
        + cfg.beta * math.sqrt(2 * math.log(step + 1) / (stats.n[layer] + 1))
        + cfg.prior_bonus * formula_7(d_t, layer, cfg.w0)
        for layer in LAYERS
    }
    return max(LAYERS, key=lambda k: scores[k])


def policy_ohme(t: int, stats: ArmStats, d_t: str, fixed: dict[str, int], cfg: Config,
                archive_traces: list[list[str]]) -> str:
    """(10)+(17) 最小具體化：共享 μ̂/n + 未見過的層拿新穎度 bonus。"""
    step = max(1, t)
    scores = {
        layer: stats.mu[layer]
        + cfg.beta * math.sqrt(2 * math.log(step + 1) / (stats.n[layer] + 1))
        + cfg.prior_bonus * formula_7(d_t, layer, cfg.w0)
        + cfg.novelty_bonus * layer_novelty(archive_traces, layer)
        for layer in LAYERS
    }
    return max(LAYERS, key=lambda k: scores[k])


def policy_fixed_s(t: int, stats: ArmStats, d_t: str, fixed: dict[str, int], cfg: Config) -> str:
    """固定政策 π₀：永遠編輯 s，作為設計文件 5.9 的基線。"""
    return "s"


def run_archive_experiment(scenario: Scenario, cfg: Config, seed: int, mode: str) -> dict:
    """每個 seed 跑 G 個 generation；mode=ohme 時跨 generation 共享 (19)(20) 統計。"""
    rng = random.Random(seed)
    shared = ArmStats()
    archive_traces: list[list[str]] = []
    generations: list[dict] = []
    cumulative = 0
    first_success_total: int | None = None

    for _ in range(cfg.archive_generations):
        if mode == "ohme":
            stats = shared
            policy = lambda t, st, d, f, c: policy_ohme(t, st, d, f, c, archive_traces)
            use_stats = True
        elif mode == "ahme":
            stats = ArmStats()
            policy = policy_ahme
            use_stats = True
        else:  # pi0_fixed_s
            stats = ArmStats()
            policy = policy_fixed_s
            use_stats = False

        run = run_policy(policy, scenario, cfg, rng, use_stats, stats=stats)
        cumulative += run["hops"]
        if first_success_total is None and run["U"] >= 1.0 - cfg.target_delta:
            first_success_total = cumulative
        archive_traces.append(run["used_layers"])
        generations.append(run)

    if first_success_total is None:
        first_success_total = cumulative

    return {
        "generations": generations,
        "hops_to_first_success": first_success_total,
        "total_hops": cumulative,
        "diversity": round(formula_22_diversity(archive_traces), 6),
        "traces": archive_traces,
        "shared_n": {k: round(v, 3) for k, v in shared.n.items()},
        "shared_mu": {k: round(v, 3) for k, v in shared.mu.items()},
    }


def compact_experiment(exp: dict) -> dict:
    """保留聚合與编辑痕迹，去掉每跳 trace（詳細 trace 另存一份樣本）。"""
    out = dict(exp)
    out["generations"] = [
        {k: v for k, v in gen.items() if k != "trace"} for gen in exp["generations"]
    ]
    return out


def aggregate_archive(experiments: list[dict]) -> dict:
    """archive 層級彙總：首個成功所需的累積 hop、後續 generation hop、多樣性。"""
    first, later, finals, ktarget, diversity = [], [], [], [], []
    stops: dict[str, int] = {}
    for exp in experiments:
        first.append(exp["hops_to_first_success"])
        diversity.append(exp["diversity"])
        for i, run in enumerate(exp["generations"]):
            finals.append(run["U"])
            ktarget.append(run["K_target"])
            if i > 0:
                later.append(run["hops"])
            stops[run["stop_reason"]] = stops.get(run["stop_reason"], 0) + 1
    out: dict = {}
    for key, vals in (("hops_to_first_success", first), ("later_gen_hops", later),
                      ("final_U", finals), ("K_target", ktarget), ("diversity", diversity)):
        m, s = mean_std(vals)
        out[key] = {"mean": round(m, 6), "std": round(s, 6)}
    out["stops"] = stops
    return out


def mean_std(values: list[float]) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    m = sum(values) / len(values)
    var = sum((x - m) ** 2 for x in values) / len(values)
    return m, math.sqrt(var)


# ---------- 輸出 ----------

def svg_line(series: dict[str, list[float]], width=640, height=260) -> str:
    if not series:
        return ""
    max_h = max(len(v) - 1 for v in series.values()) or 1
    pad_l, pad_b, pad_t = 46, 30, 16
    x = lambda i: pad_l + i * (width - pad_l - 16) / max_h
    y = lambda v: height - pad_b - v * (height - pad_b - pad_t)
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="U vs hop">',
        '<rect width="100%" height="100%" fill="#fff"/>',
    ]
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        yy = y(frac)
        parts.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{width-16}" y2="{yy:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="6" y="{yy+4:.1f}" font-size="11" fill="#555">{frac:.2f}</text>')
    colors = {"O-HME": "#059669", "AHME": "#2563eb", "π₀(固定 s)": "#dc2626"}
    for name, vals in series.items():
        color = colors.get(name, "#059669")
        pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        parts.append(f'<text x="{width-150}" y="18" font-size="12" fill="{color}">■ {name}</text>')
    parts.append(f'<text x="{width//2}" y="{height-6}" font-size="11" fill="#555" text-anchor="middle">hop 數</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def svg_bars(mu: dict[str, float], width=640, height=210) -> str:
    pad_l, pad_b = 46, 28
    maxv = max([abs(v) for v in mu.values()] + [0.1])
    row_h = (height - pad_b - 12) / len(LAYERS)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="arm mu">',
             '<rect width="100%" height="100%" fill="#fff"/>']
    for i, layer in enumerate(LAYERS):
        v = mu.get(layer, 0.0)
        yy = 12 + i * row_h
        w = abs(v) / maxv * (width - pad_l - 90)
        parts.append(f'<text x="8" y="{yy+row_h*0.65:.1f}" font-size="12" fill="#333">{layer}</text>')
        parts.append(f'<rect x="{pad_l}" y="{yy:.1f}" width="{w:.1f}" height="{row_h*0.5:.1f}" fill="#2563eb"/>')
        parts.append(f'<text x="{pad_l+w+6:.1f}" y="{yy+row_h*0.65:.1f}" font-size="11" fill="#555">{v:.3f}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def render_html(payload: dict, out: Path) -> None:
    cfg = payload["config"]
    rows = []
    policies = (("ohme", "O-HME（archive 共享）"),
                ("ahme", "AHME（branch-local）"),
                ("pi0_fixed_s", "π₀（固定 s）"))
    for sc in payload["scenarios"]:
        for policy, label in policies:
            agg = sc["results"][policy]["agg"]
            first = agg["hops_to_first_success"]
            later = agg["later_gen_hops"]
            rows.append(
                f"<tr><td>{sc['name']}</td><td>{label}</td>"
                f"<td>{first['mean']:.2f}±{first['std']:.2f}</td>"
                f"<td>{later['mean']:.2f}±{later['std']:.2f}</td>"
                f"<td>{agg['final_U']['mean']:.3f}</td>"
                f"<td>{agg['K_target']['mean']:.2f}</td>"
                f"<td>{agg['diversity']['mean']:.3f}</td><td>{agg['stops']}</td></tr>"
            )
    first = payload["scenarios"][0]
    series = {label: first["results"][key]["sample_trajectory"]
              for label, key in (("O-HME", "ohme"), ("AHME", "ahme"),
                                 ("π₀(固定 s)", "pi0_fixed_s"))}
    mapping_rows = "".join(
        f"<tr><td>{k}</td><td>{v}</td></tr>"
        for k, v in first["layer_names"].items()
    )
    scenario_rows = "".join(
        f"<tr><td>{sc['name']}</td><td>{sc['key']}</td>"
        f"<td>{json.dumps(sc['allocation'], ensure_ascii=False)}</td>"
        f"<td>{json.dumps(sc['children'], ensure_ascii=False)}</td></tr>"
        for sc in payload["scenarios"]
    )
    html = f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><title>AHME 公式演示</title>
<style>
 body{{font-family:system-ui,"Noto Sans TC",sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#111}}
 table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:14px}}
 th,td{{border:1px solid #ddd;padding:.45rem;text-align:left;vertical-align:top}}
 th{{background:#f3f4f6}} code{{background:#f3f4f6;padding:.1rem .3rem;border-radius:3px}}
 .note{{background:#fffbeb;border-left:4px solid #f59e0b;padding:.8rem 1rem}}
</style></head><body>
<h1>AHME / O-HME 數學公式演示工具 · 三情境</h1>
<p>純標準庫、deterministic mock。公式 (1)–(16) 與 (17)–(23) 逐條實作於
<code>experiments/ahmc_demo.py</code>。</p>
<div class="note"><strong>誠實標註</strong>：三個情境的層語義、依賴樹、案例配置都是
<strong>我們為測試台建構的，不是論文事實，也不是真實專家系統</strong>。本頁沒有任何真實模型數字。
O-HME 在此只是「archive 共享統計 + 層級新穎度 bonus」的最小具體化，
<strong>不是完整的 (17)–(23) harness</strong>：沒有從 archive 父代狀態繼續編輯，
也沒有做 (21) 分層評估與 (23) 的自動偵測器。
指標「首個成功累積 hop」若三種政策相同，如實呈現，不作有利解讀。</div>
<h2>1. 六層角色在三情境的對應</h2>
<table><tr><th>層</th><th>{first['name']} 的含義</th></tr>{mapping_rows}</table>
<h2>2. 情境配置（公式 (15) 的 V_D，依賴樹為測試台建構）</h2>
<table><tr><th>情境</th><th>key</th><th>案例配置</th><th>依賴樹</th></tr>{scenario_rows}</table>
<h2>3. 參數</h2><pre>{json.dumps(cfg, ensure_ascii=False, indent=2)}</pre>
<h2>4. 彙總（{cfg['seeds']} seeds × {cfg['archive_generations']} generations，mean±std）</h2>
<table><tr><th>情境</th><th>政策</th><th>首個成功累積 hop</th><th>後續 generation hop</th>
<th>final U</th><th>K_target (15)</th><th>痕迹多樣性 (22)</th><th>停止原因</th></tr>
{''.join(rows)}</table>
<h2>5. U 隨 hop 變化（{first['name']}，第 1 個 generation／單一 seed）</h2>{svg_line(series)}
<h2>6. (19)(20) 共享 μ̂_ℓ（{first['name']}，O-HME）</h2>{svg_bars(first['results']['ohme']['sample_mu'])}
<h2>公式索引</h2>
<p>(1) 層級編輯 · (2) U · (3) ΔU · (4) headroom · (5) ρ · (6) J · (7) 診斷先驗 ·
(8)(9) UCB 統計 · (10) 路由器 · (11) V_t · (12) 停止 · (13) h_t ·
(14) F(b) 前沿 · (15) K_D(δ) · (16) ρ^distill ·
(17) Jaccard 新穎度 · (18) softmax 父代分數 · (19)(20) archive 共享統計 ·
(21) 分層評估 · (22) 痕跡多樣性 · (23) 安全守門</p>
<p>知識圖譜：<a href="graphify-out/graph.html">graphify-out/graph.html</a> ·
稽核報告：<a href="graphify-out/GRAPH_REPORT.md">GRAPH_REPORT.md</a></p>
</body></html>"""
    out.write_text(html, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="AHME / O-HME 數學公式演示工具（三情境）")
    ap.add_argument("--beta", type=float, default=1.2)
    ap.add_argument("--lambda", dest="lam", type=float, default=0.05)
    ap.add_argument("--w0", type=float, default=0.25)
    ap.add_argument("--prior-bonus", type=float, default=1.0)
    ap.add_argument("--novelty-bonus", type=float, default=0.5)
    ap.add_argument("--generations", type=int, default=3)
    ap.add_argument("--p-diag", type=float, default=0.8)
    ap.add_argument("--budget", type=int, default=12)
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--out-dir", default=str(Path(__file__).parent))
    args = ap.parse_args()

    cfg = Config(beta=args.beta, lam=args.lam, w0=args.w0,
                 prior_bonus=args.prior_bonus, novelty_bonus=args.novelty_bonus,
                 archive_generations=args.generations, p_diag=args.p_diag,
                 budget=args.budget, seeds=args.seeds)

    policies = (("ohme", "O-HME（archive 共享）"),
                ("ahme", "AHME（branch-local）"),
                ("pi0_fixed_s", "π₀（固定 s）"))
    scenario_results = []
    for sc in SCENARIOS:
        results: dict = {}
        for mode, label in policies:
            exps = [run_archive_experiment(sc, cfg, s, mode) for s in range(cfg.seeds)]
            results[mode] = {
                "agg": aggregate_archive(exps),
                "sample_trajectory": exps[0]["generations"][0]["trajectory"],
                "sample_mu": exps[0]["shared_mu"],
                "sample_traces": exps[0]["traces"],
                "sample_trace": exps[0]["generations"][0]["trace"],
                "all_experiments": [compact_experiment(e) for e in exps],
            }
        scenario_results.append({
            "key": sc.key,
            "name": sc.name,
            "layer_names": sc.layer_names,
            "allocation": sc.allocation,
            "children": sc.children,
            "needs": sc.needs,
            "results": results,
        })

    payload = {
        "config": asdict(cfg),
        "mock_semantics": {
            "note": "三情境的層語義／依賴樹／案例配置均為測試台建構，非論文事實；無真實模型數字",
            "prior_note": "prior_bonus 把 (7) 先驗直接接進 (10) 決策分數，是演示工具的具體化",
            "novelty_note": "novelty_bonus 把 (17) 的 Jaccard 新穎度簡化為層級 bonus 進 (10)，是演示工具的具體化",
            "scope_note": "O-HME 只實作 archive 共享統計與層級新穎度；未做 (18) 父代 softmax、(21) 分層評估、(23) 自動偵測",
        },
        "scenarios": scenario_results,
        "formula_16_example": round(formula_16(3, 7, cfg.eps), 6),
        "formula_14_example": round(formula_14(0.75, 0.1, 2), 6),
        "formula_17_example": round(formula_17_jaccard(["s", "ψ"], ["ψ", "σ"]), 6),
        "formula_18_example": round(formula_18_score(0.8, 0.6, 2, 0.5,
                                                     eta=(1.0, 0.5, 0.25, cfg.eta4),
                                                     temperature=cfg.temperature), 6),
        "formula_22_example": round(formula_22_diversity([["s", "ψ"], ["ψ", "σ"], ["σ", "α"]]), 6),
        "formula_23_example": formula_23_gate(True, False, False),
    }
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ahmc_demo.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    render_html(payload, out_dir / "ahmc_demo.html")

    print(f"AHME / O-HME 公式演示（{cfg.seeds} seeds × {cfg.archive_generations} generations, "
          f"B={cfg.budget}, β={cfg.beta}, λ={cfg.lam}, w0={cfg.w0}, "
          f"F={cfg.prior_bonus}, 新穎度={cfg.novelty_bonus}）")
    for sc in scenario_results:
        print(f"情境：{sc['name']}")
        for mode, label in policies:
            agg = sc["results"][mode]["agg"]
            first = agg["hops_to_first_success"]
            later = agg["later_gen_hops"]
            print(f"  {label:22s} 首成功={first['mean']:.2f}±{first['std']:.2f}  "
                  f"後續hop={later['mean']:.2f}±{later['std']:.2f}  "
                  f"final_U={agg['final_U']['mean']:.3f}  "
                  f"多樣性={agg['diversity']['mean']:.3f}  stops={agg['stops']}")
    p = payload
    print(f"  (14) F={p['formula_14_example']}  (16) ρ={p['formula_16_example']}  "
          f"(17) Δ={p['formula_17_example']}  (18) score={p['formula_18_example']}  "
          f"(22) Div={p['formula_22_example']}  (23) gate={p['formula_23_example']}")
    print(f"  輸出：{out_dir/'ahmc_demo.json'}、{out_dir/'ahmc_demo.html'}")


if __name__ == "__main__":
    main()
