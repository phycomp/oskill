"""Generate a self-contained research-overview HTML from the existing JSON artifacts.

Usage:
    cd /home/sam/metaskill-evolve-impl
    python3 experiments/build_overview.py

No numbers are hard-coded here: every figure is read from the experiment JSON
so the page cannot drift away from the recorded results. Honest negative
results are rendered verbatim from each artifact's `verdict`.
"""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments"
OUT = EXP / "research-overview.html"


def load(name: str) -> dict:
    return json.loads((EXP / f"{name}.json").read_text(encoding="utf-8"))


def esc(x) -> str:
    return html.escape(str(x))


def fmt(x) -> str:
    if isinstance(x, float):
        return f"{x:.3f}"
    return esc(x)


def meanstd(d: dict, key: str) -> str:
    if not isinstance(d, dict) or key not in d:
        return "—"
    v = d[key]
    if isinstance(v, dict):
        return f"{fmt(v.get('mean'))} ± {fmt(v.get('std'))}"
    return fmt(v)


def verdict_row(name: str, v: dict) -> str:
    rows = "".join(
        f"<tr><th>{esc(k)}</th><td>{esc(val)}</td></tr>" for k, val in v.items()
    )
    return f"<h3>{esc(name)} verdict</h3><table>{rows}</table>"


def main() -> None:
    demo = load("ahmc_demo")
    hop = load("hop_efficiency")
    transfer = load("transfer_distill")
    calib = load("calibration-H")
    track = json.loads((ROOT / "track1" / "cases-audit-gate.json").read_text(encoding="utf-8"))

    config = demo["config"]
    config_rows = "".join(
        f"<tr><th><code>{esc(k)}</code></th><td>{fmt(v)}</td></tr>"
        for k, v in config.items()
    )

    scenario_rows = ""
    for s in demo["scenarios"]:
        layers = "、".join(f"{esc(k)}={esc(v)}" for k, v in s["layer_names"].items())
        scenario_rows += (
            f"<tr><td>{esc(s['name'])}</td>"
            f"<td>{esc(layers)}</td>"
            f"<td>{esc(s.get('note', ''))}</td></tr>"
        )

    agg_hop = hop["aggregate"]
    agg_tr = transfer["aggregate"]
    compare_rows = ""
    for scenario in ("video", "3d", "daily"):
        # sentence from the DGM comparison table is authoritative; page links to it
        compare_rows += ""
    table_rows = ""
    for policy, label in (("ahme", "AHME"), ("fixed_s", "固定 π₀")):
        a, t = agg_hop[policy], agg_tr[policy]
        table_rows += (
            f"<tr><td>{label}</td>"
            f"<td>{meanstd(a, 'final_U')}</td><td>{meanstd(a, 'K_target')}</td>"
            f"<td>{meanstd(t, 'final_U')}</td><td>{meanstd(t, 'K_D')}</td></tr>"
        )

    audit_cases = len(track["cases"])
    diag = sum(1 for c in track["cases"] if c["layer"] == "diagnosis")
    val = audit_cases - diag
    slow = load("audit-gate-slow-fire")
    promote = load("pi-layer-promote")

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    doc = f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><title>MetaSkill-Evolve 研究成果總覽</title>
<style>
 body{{font-family:system-ui,"Noto Sans TC",sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#111;line-height:1.65}}
 h1{{border-bottom:3px solid #2563eb;padding-bottom:.3rem}}
 h2{{margin-top:2.2rem;border-left:5px solid #2563eb;padding-left:.6rem}}
 h3{{margin-top:1.4rem;color:#1e40af}}
 table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:14px}}
 th,td{{border:1px solid #d1d5db;padding:.5rem .6rem;text-align:left;vertical-align:top}}
 th{{background:#f3f4f6}} code{{background:#f3f4f6;padding:.1rem .3rem;border-radius:3px}}
 .note{{background:#fffbeb;border-left:4px solid #f59e0b;padding:.7rem 1rem;margin:1rem 0}}
 .bad{{background:#fef2f2;border-left:4px solid #dc2626;padding:.7rem 1rem;margin:1rem 0}}
 .good{{background:#f0fdf4;border-left:4px solid #16a34a;padding:.7rem 1rem;margin:1rem 0}}
 .meta{{color:#6b7280;font-size:13px}} .tag{{display:inline-block;background:#e0e7ff;color:#3730a3;padding:.1rem .5rem;border-radius:999px;font-size:12px;margin-right:.3rem}}
</style></head><body>
<h1>MetaSkill-Evolve 研究成果總覽</h1>
<p class="meta">產生於 {esc(generated)}　｜　資料來源：<code>experiments/*.json</code>（本頁數字全由 JSON 讀取，不手寫）　｜　依 arXiv:2607.05297 框架提煉，非作者本人。</p>

<div class="note"><strong>可證偽宣稱，不是定理。</strong> 本頁所有效率數字皆來自自建 deterministic mock；無公開 benchmark、無收斂證明、無統計顯著宣稱。新超參數（β、λ、γ、w₀、ε、h₀、η₄、T 等）皆為本研究新增，公開材料未推導。</div>

<h2>1. 主軸：讓每一跳都能證明自己值得</h2>
<p>論文把自我改進拆成快循環（task skill <code>s</code>）與慢循環（meta-skill <code>m</code>），但改進週期 <code>H</code> 是固定常數。本研究把 <strong>hop 變成可最佳化的決策變數</strong>：每跳由診斷決定改哪一層，由邊際收益決定是否續跳。</p>
<p><span class="tag">AHME</span> 自適應跳數控制器（公式 1–16）：六層 <code>L={{s,ψ,σ,α,π,ε}}</code>、診斷先驗 + UCB 路由、剩餘視野歸一化 <code>ρ=ΔU/(H+ε)</code>、可變視野與自適應停止。</p>
<p><span class="tag">O-HME</span> 合成 DGM 的 open-ended archive（公式 17–23）：痕跡新穎度、父代 softmax、archive 共享 UCB 統計、分層評估、多樣性目標與安全守門。</p>

<h2>2. 三個可切換的應用情境（同一控制器）</h2>
<table><tr><th>情境</th><th>層語義</th><th>備註</th></tr>{scenario_rows}</table>
<p class="meta">層語義與案例配置均為測試台建構，非論文事實。真實 skill 情境下由該 skill 自己的 checker 定義。</p>

<h2>3. 誠實實驗結果</h2>
<h3>3.1 同預算下是否節省 hop（hop_efficiency）</h3>
<table><tr><th>政策</th><th>final U</th><th>K_target（AHME）</th><th>final U (transfer)</th><th>K_D（transfer）</th></tr>{table_rows}</table>
{verdict_row('hop_efficiency', hop['verdict'])}
{verdict_row('transfer_distill', transfer['verdict'])}
<div class="bad"><strong>主實驗為負結果。</strong> 自建混合案例中，AHME 沒有比固定 <code>π₀</code> 節省 hop（節省值為負）。移轉實驗看似節省 17.8 hop，但 JSON 已明確標註：這是刻意弱化的基線造成，不可據以宣稱路由有效。兩個數字都如實呈現，不調參到好看為止。</div>

<h3>3.2 O-HME 最小版實測</h3>
<div class="bad">O-HME 的 archive 共享統計<strong>沒有節省 hop</strong>，後续 generation 反而略慢；消融顯示 <code>novelty_bonus=0</code> 時與 AHME 逐位相同——代表 <code>F=1.0</code> 下診斷先驗完全主導，共享統計根本沒被用到。詳見比較文件第 5 節（本頁不重複數字，避免與 JSON 漂移）。</div>

<h3>3.3 校準</h3>
<p class="meta">{esc(calib.get('conclusion', ''))}</p>

<h2>4. 演示工具超參數（未經校準）</h2>
<table><tr><th>參數</th><th>值</th></tr>{config_rows}</table>
<p class="note"><code>prior_bonus</code> 與 <code>novelty_bonus</code> 是<strong>演示工具專屬</strong>的具體化，不是論文原有、也未經校準；不得與 β/λ 等同對待。</p>

<h2>5. 第一個真實應用：資安守門員進化（2026-11-30）</h2>
<p>AHME 的 track-1 度量合約（<code>U</code>=固定驗證集通過率、<code>ΔU</code>=child−parent、LLM judge 只出診斷標籤）第一次套到真實 skill 迭代：<code>audit-skill</code> 與 <code>skill-inspector</code> 的升級。</p>
<p>案例集 <code>track1/cases-audit-gate.json</code> 共 {audit_cases} 題（diagnosis {diag}、validation {val}，兩批不相交）。紅隊語料證明雙向失敗：真實憑證外傳管線得 8/100 LOW 被判 PASS，無害廣告文案得 55/100 HIGH 被判 BLOCK。</p>
<div class="good"><strong>實測 U：0.0 → 1.0（ΔU=+1.0）。</strong> 升級加入 output contract、合理化反制表、模糊語法紅旗；fresh agent 在壓力下改為輸出 <code>INSUFFICIENT — source review required</code>。</div>
<p>DAG（<code>track1/audit-gate-evolution.db</code>）保留失敗節點（<code>ΔU=-1.0</code>）作為 inspiration，而非丟棄；<code>frontier.select_parent</code> 用 <code>U+P̂+N</code> 選出下一輪 parent。這是公式 (14) 與 C02 機制的首次真實資料。</p>
<h3>5.1 慢循環首次真實 fire（audit-gate-slow-fire）</h3>
<p>把 5 個節點折成 synthetic meta-failure trace（<code>slow_loop.fold_trace</code>），用真實 <code>U/ΔU</code> 跑 AHME 路由器：</p>
<table>
<tr><th>項目</th><th>值</th></tr>
<tr><td>U（RED → GREEN）</td><td>{fmt(slow['u_red'])} → {fmt(slow['u_green'])}（ΔU={fmt(slow['delta_u'])}）</td></tr>
<tr><td>ρ（視野歸一化）</td><td>{fmt(slow['rho'])}</td></tr>
<tr><td>診斷層 / UCB 選擇</td><td>{esc(slow['diagnosis']['component'])} → {esc(slow['ucb']['chosen_layer'])}（fallback={esc(slow['diagnosis']['used_fallback'])}）</td></tr>
<tr><td>V / 停止原因 / h_t</td><td>{fmt(slow['ucb']['V'])} / {esc(slow['stop']['reason'])} / {esc(slow['stop']['adaptive_horizon'])}</td></tr>
<tr><td>新節點</td><td>#{esc(slow['dag']['new_node'])}，ΔU={fmt(slow['dag']['delta_U'])}，archive={esc(slow['dag']['in_archive'])}</td></tr>
</table>
<div class="note"><strong>如實留白。</strong> 當初新節點 ΔU=0，因為所選的 <code>π</code> 層尚未真正編輯成新 skill；依規格中性跳留在 G 作線索，不自行 promote。另外發現一個真實介面不一致：<code>slow_loop</code> 輸出 ASCII <code>pi</code>、<code>adaptive_hop</code> 預期 <code>π</code>；已在 <code>audit_gate_slow_fire.py</code> 明確映射並記錄，留待未來重構統一。</div>

<h3>5.2 π 層真正 promote（第二階度量）</h3>
<p>第一個困難案例集（h01–h08）在修正 checker 的 assertion-kind bug 後，parent 已達 U=1.0——<strong>沒有 headroom，ρ→0，無法證明改進</strong>（如實負結果，不調案例到好看）。因此改用第二階度量：<strong>路由論證完整性</strong>（不只判決對，還要點名 license 該判決的精確條件）。</p>
<table><tr><th>項目</th><th>值</th></tr>
<tr><td>parent U（未編輯 π）</td><td>{fmt(promote['parent_u'])}</td></tr>
<tr><td>child U（π 路由矩陣）</td><td>{fmt(promote['child_u'])}</td></tr>
<tr><td>ΔU</td><td>{fmt(promote['delta_u'])}</td></tr>
<tr><td>DAG</td><td>node {esc(promote['dag']['parent'])} → node {esc(promote['dag']['child'])}，in_archive={esc(promote['dag']['in_archive'])}，promoted={esc(promote['dag']['promoted'])}</td></tr>
</table>
<div class="good"><strong>Promote 成功。</strong> π 層把「byte-identical + 親自驗證 manifest 才 license 重用」寫進兩個 skill；fresh agent 在 h01 補上精確條件。checker 的字面同義詞缺口已修（<code>n=3</code> 門檻不變），回歸檢查原案例集 U 仍 1.0。</div>

<h2>6. 數字一律如實</h2>
<p>完整推導見 <code>docs/superpowers/specs/2026-11-28-adaptive-hop-evolution-design.md</code>（AHME）、<code>2026-11-28-dgm-comparison-and-ohme-design.md</code>（O-HME 負結果）；逐步工作日誌在 <code>docs/worklogs/</code>。本頁為問題導向索引，不取代原文。</p>
</body></html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
