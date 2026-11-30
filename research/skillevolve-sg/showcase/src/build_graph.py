"""建立 SkillEvolve-SG 展示用知識圖譜（只讀來源，輸出全部落在 showcase/）。

合併三層：
1. graphify 既有規格圖譜（graphify-out/graph.json）——規格/設計文件的語意節點。
2. 核心模組與符號——以正則靜態掃描 .py 的 def/class，不改任何原始檔。
3. 實驗 JSON、論文，以及「演算法元件 ↔ 模組 ↔ 實驗」的實作／驗證／引用邊。

輸出（皆為新增檔，不覆蓋既有檔）：
- showcase/skillevolve_graph.json  節點／邊／超邊 + meta
- showcase/module_map.mmd          Mermaid 原始碼（可貼到任何支援 Mermaid 的地方）
- showcase/module_map.html         Mermaid 靜態嵌入（CDN 載入；離線時降級為文字）

用法：
    python3 showcase/src/build_graph.py
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]  # research/skillevolve-sg
SHOWCASE = BASE / "showcase"
GRAPHIFY = BASE / "graphify-out" / "graph.json"

# ---------------------------------------------------------------------------
# 靜態清冊（只描述「有哪些檔、連到哪」，不抄任何實驗數字）
# ---------------------------------------------------------------------------

MODULES = [
    ("adaptive_hop", "adaptive_hop.py", "AHME 控制器：UCB 路由、自適應視野、停止規則"),
    ("fast_loop", "fast_loop.py", "快迴圈：task skill s 的編輯與 ΔU 評估"),
    ("slow_loop", "slow_loop.py", "慢迴圈：meta-skill m 的折疊與提議"),
    ("frontier", "frontier.py", "Frontier 評分 F=η₁U+η₂P̂+η₃N 與父代選擇"),
    ("mes_dag", "mes_dag.py", "共用 SQLite DAG 與分支狀態 b=(s,m,h,τ)"),
    ("skillevolve_sg", "skillevolve_sg.py", "元件 A/B/C：安全閘門、跨域重用、契約合成"),
    ("main", "main.py", "mock 原型：把快慢迴圈與 DAG 串起來"),
    ("factorial_2x2", "experiments/factorial_2x2.py", "2×2 全因子執行器"),
    ("run_factorial", "experiments/local_llm/run_factorial.py", "本機 LLM 2×2 執行器"),
]

COMPONENTS = [
    ("comp:AHME", "AHME 自適應跳數控制器（公式 1–16）", "adaptive_hop"),
    ("comp:fast", "快迴圈（task skill s）", "fast_loop"),
    ("comp:slow", "慢迴圈（meta-skill m）", "slow_loop"),
    ("comp:frontier", "Frontier 評分與父代選擇", "frontier"),
    ("comp:ohme", "O-HME（archive 共享 + 痕跡新穎度，公式 17–23）", "adaptive_hop"),
    ("comp:A", "元件 A 安全閘門（Phase 1：設計＋動機證據）", "skillevolve_sg"),
    ("comp:B", "元件 B 跨域重用（K_D，Phase 1：controller 重用）", "skillevolve_sg"),
    ("comp:C", "元件 C 契約合成（deterministic 映射）", "skillevolve_sg"),
    ("comp:contract", "U/ΔU 共用契約 + SQLite DAG", "mes_dag"),
]

EXPERIMENTS = [
    (
        "exp:hop_efficiency",
        "experiments/hop_efficiency.json",
        "hop_efficiency（40 seeds 跳效率）",
        ["adaptive_hop", "fast_loop"],
    ),
    (
        "exp:transfer_distill",
        "experiments/transfer_distill.json",
        "transfer_distill（K_D 跨域移轉）",
        ["adaptive_hop", "skillevolve_sg"],
    ),
    (
        "exp:audit_gate_slow_fire",
        "experiments/audit-gate-slow-fire.json",
        "audit-gate-slow-fire（慢迴圈實火）",
        ["slow_loop", "adaptive_hop", "mes_dag"],
    ),
    (
        "exp:pi_layer_promote",
        "experiments/pi-layer-promote.json",
        "pi-layer-promote（π 層晉升）",
        ["mes_dag", "frontier"],
    ),
    (
        "exp:ahmc_demo",
        "experiments/ahmc_demo.json",
        "ahmc_demo（O-HME 最小實作）",
        ["adaptive_hop", "frontier", "mes_dag"],
    ),
    (
        "exp:sensitivity",
        "experiments/sensitivity.json",
        "sensitivity（H／η 敏感度）",
        ["mes_dag", "frontier"],
    ),
    (
        "exp:calibration_H",
        "experiments/calibration-H.json",
        "calibration-H（H=2 vs 4）",
        ["mes_dag", "frontier"],
    ),
    (
        "exp:design_2x2",
        "experiments/design-2x2.json",
        "design-2x2（2×2 設計矩陣）",
        ["factorial_2x2"],
    ),
    (
        "exp:factorial_local",
        "experiments/local_llm/factorial-2x2-local.json",
        "factorial-2x2-local（qwen2.5:3b CPU）",
        ["run_factorial"],
    ),
    (
        "exp:factorial_dryrun",
        "experiments/local_llm/factorial-2x2-dryrun.json",
        "factorial-2x2-dryrun（mock，非真實）",
        ["run_factorial"],
    ),
]

PAPER = (
    "paper:skillevolve-sg",
    "paper/skillevolve-sg.md",
    "SkillEvolve-SG 論文（Phase-1 draft）",
)


def safe_id(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z_]", "_", text)


def scan_symbols(rel_path: str) -> list[str]:
    path = BASE / rel_path
    if not path.exists():
        return []
    names = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^(?:def|class)\s+([A-Za-z_]\w*)", line)
        if m:
            names.append(m.group(1))
    return names


def main() -> None:
    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    def add_node(
        node_id: str,
        label: str,
        kind: str,
        group: str,
        source: str | None = None,
        **extra,
    ) -> None:
        if node_id in nodes:
            return
        item = {
            "id": node_id,
            "label": label,
            "kind": kind,
            "group": group,
            "source": source,
        }
        item.update(extra)
        nodes[node_id] = item

    def add_edge(
        src: str, dst: str, relation: str, confidence: str = "INFERRED"
    ) -> None:
        if src in nodes and dst in nodes:
            edges.append(
                {
                    "source": src,
                    "target": dst,
                    "relation": relation,
                    "confidence": confidence,
                }
            )

    # 1) graphify 既有規格圖譜 -------------------------------------------------
    graphify_meta = {"present": GRAPHIFY.exists()}
    if GRAPHIFY.exists():
        raw = json.loads(GRAPHIFY.read_text(encoding="utf-8"))
        id_map: dict[str, str] = {}
        for n in raw.get("nodes", []):
            nid = f"spec:{n['id']}"
            id_map[n["id"]] = nid
            add_node(
                nid,
                n.get("label", n["id"]),
                "graphify",
                n.get("community_name")
                or n.get("file_type")
                or f"Community {n.get('community')}",
                n.get("source_file"),
                community=n.get("community"),
                file_type=n.get("file_type"),
            )
        for link in raw.get("links", []):
            s = id_map.get(link.get("source"))
            t = id_map.get(link.get("target"))
            if s and t:
                edges.append(
                    {
                        "source": s,
                        "target": t,
                        "relation": link.get("relation", "related"),
                        "confidence": link.get("confidence", "EXTRACTED"),
                    }
                )
        graphify_meta.update(
            {
                "nodes": len(raw.get("nodes", [])),
                "links": len(raw.get("links", [])),
                "hyperedges": len(raw.get("hyperedges", [])),
            }
        )

    # 2) 模組與符號 -------------------------------------------------------------
    for key, rel, desc in MODULES:
        mid = f"mod:{key}"
        add_node(mid, f"{Path(rel).name} — {desc}", "module", "核心模組", rel)
        for sym in scan_symbols(rel):
            sid = f"sym:{key}:{sym}"
            add_node(sid, sym, "symbol", "核心模組", rel, module=key)
            add_edge(mid, sid, "defines", "EXTRACTED")

    # 3) 演算法元件 -------------------------------------------------------------
    for cid, label, module_key in COMPONENTS:
        add_node(cid, label, "component", "演算法元件")
        add_edge(cid, f"mod:{module_key}", "implements", "INFERRED")

    # 4) 實驗與結果 -------------------------------------------------------------
    for eid, rel, label, module_keys in EXPERIMENTS:
        present = (BASE / rel).exists()
        add_node(eid, label, "experiment", "實驗與結果", rel, present=present)
        for mk in module_keys:
            add_edge(eid, f"mod:{mk}", "validates", "INFERRED")

    # 5) 論文 -------------------------------------------------------------------
    pid, rel, label = PAPER
    add_node(pid, label, "paper", "論文", rel, present=(BASE / rel).exists())
    for cid, *_ in COMPONENTS:
        add_edge(pid, cid, "describes", "INFERRED")
    for eid, *_ in EXPERIMENTS:
        add_edge(pid, eid, "cites", "INFERRED")

    # 6) 跨層補充邊（實作/驗證/對照，皆為作者整理，標 INFERRED） -----------------
    add_edge("exp:hop_efficiency", "comp:AHME", "evaluates")
    add_edge("exp:transfer_distill", "comp:B", "evaluates")
    add_edge("exp:ahmc_demo", "comp:ohme", "evaluates")
    add_edge("exp:design_2x2", "exp:factorial_local", "designs")
    add_edge("exp:factorial_dryrun", "exp:factorial_local", "precedes")

    # ---------------------------------------------------------------------------
    payload = {
        "meta": {
            "generated": datetime.now(timezone.utc).isoformat(),
            "builder": "showcase/src/build_graph.py",
            "sources": {
                "graphify": str(GRAPHIFY.relative_to(BASE)),
                "modules": [rel for _, rel, _ in MODULES],
                "experiments": [rel for _, rel, _, _ in EXPERIMENTS],
                "paper": rel,
            },
            "graphify": graphify_meta,
            "note": (
                "graphify 節點來自既有圖譜（EXTRACTED/INFERRED/AMBIGUOUS 沿用原值）；"
                "module/symbol/experiment/component/paper 節點由本腳本靜態掃描與清冊建立；"
                "跨層『implements/validates/cites/evaluates』為作者整理，一律標 INFERRED。"
            ),
        },
        "nodes": list(nodes.values()),
        "edges": edges,
        "hyperedges": [],
    }
    SHOWCASE.mkdir(parents=True, exist_ok=True)
    out_json = SHOWCASE / "skillevolve_graph.json"
    out_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    # ---------------------------------------------------------------------------
    # Mermaid（工程層：論文 → 元件 → 模組 → 實驗），節點數受控以保持可讀
    # ---------------------------------------------------------------------------
    lines = ["flowchart LR"]
    lines.append('  subgraph PAPERGRP["論文"]')
    lines.append(f'    P["SkillEvolve-SG 論文"]')
    lines.append("  end")
    lines.append('  subgraph COMPGRP["演算法元件"]')
    comp_ids = {}
    for cid, label, _ in COMPONENTS:
        mid = safe_id(cid)
        comp_ids[cid] = mid
        short = label.split("（")[0]
        lines.append(f'    {mid}["{short}"]')
    lines.append("  end")
    lines.append('  subgraph MODGRP["核心模組"]')
    mod_ids = {}
    for key, rel, _ in MODULES:
        mid = safe_id(f"mod:{key}")
        mod_ids[key] = mid
        lines.append(f'    {mid}["{Path(rel).name}"]')
    lines.append("  end")
    lines.append('  subgraph EXPGRP["實驗與結果"]')
    exp_ids = {}
    for eid, _, label, _ in EXPERIMENTS:
        mid = safe_id(eid)
        exp_ids[eid] = mid
        short = label.split("（")[0]
        lines.append(f'    {mid}["{short}"]')
    lines.append("  end")
    for cid, _, mk in COMPONENTS:
        lines.append(f"  P --> {comp_ids[cid]}")
        lines.append(f"  {comp_ids[cid]} --> {mod_ids[mk]}")
    for eid, _, _, mks in EXPERIMENTS:
        for mk in mks:
            lines.append(f"  {mod_ids[mk]} -.-> {exp_ids[eid]}")
    mermaid = "\n".join(lines) + "\n"
    (SHOWCASE / "module_map.mmd").write_text(mermaid, encoding="utf-8")

    html = (
        '<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">'
        "<title>SkillEvolve-SG 工程層圖譜</title>"
        "<style>body{font-family:system-ui,'Noto Sans TC',sans-serif;margin:0;padding:12px;"
        "background:#fff;color:#111}#note{font-size:12px;color:#6b7280;margin-bottom:8px}</style>"
        "</head><body>"
        '<div id="note">實線＝元件實作模組；虛線＝模組被實驗驗證。'
        "規格語意圖請看 graphify 的 graph.html。</div>"
        '<pre class="mermaid">' + mermaid + "</pre>"
        '<script type="module">'
        "import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';"
        "mermaid.initialize({startOnLoad:true, theme:'neutral'});"
        "</script></body></html>"
    )
    (SHOWCASE / "module_map.html").write_text(html, encoding="utf-8")

    kinds: dict[str, int] = {}
    for n in nodes.values():
        kinds[n["kind"]] = kinds.get(n["kind"], 0) + 1
    print(f"nodes={len(nodes)} edges={len(edges)} kinds={kinds}")
    print(f"wrote {out_json.relative_to(BASE)}, module_map.mmd, module_map.html")


if __name__ == "__main__":
    main()
