"""同源資料層：所有視圖只從這裡讀資料，缺檔一律回 None 並記錄 errors，不編造。

來源（全部只讀）：
- graphify-out/graph.json、graph.html、GRAPH_REPORT.md
- showcase/skillevolve_graph.json（由 build_graph.py 產生）
- experiments/*.json、experiments/local_llm/*.json
- paper/skillevolve-sg.md
"""

from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]  # research/skillevolve-sg
GRAPHIFY = BASE / "graphify-out"
SHOWCASE = BASE / "showcase"

EXP_FILES = {
    "hop_efficiency": "experiments/hop_efficiency.json",
    "transfer_distill": "experiments/transfer_distill.json",
    "design_2x2": "experiments/design-2x2.json",
    "audit_gate_slow_fire": "experiments/audit-gate-slow-fire.json",
    "pi_layer_promote": "experiments/pi-layer-promote.json",
    "ahmc_demo": "experiments/ahmc_demo.json",
    "sensitivity": "experiments/sensitivity.json",
    "calibration_H": "experiments/calibration-H.json",
    "factorial_local": "experiments/local_llm/factorial-2x2-local.json",
    "factorial_dryrun": "experiments/local_llm/factorial-2x2-dryrun.json",
}


def _read_json(path: Path, errors: list[str]) -> dict | None:
    if not path.exists():
        errors.append(f"MISSING: {path.relative_to(BASE)}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"UNREADABLE: {path.relative_to(BASE)}（{type(exc).__name__}）")
        return None


def _read_text(path: Path, errors: list[str]) -> str:
    if not path.exists():
        errors.append(f"MISSING: {path.relative_to(BASE)}")
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        errors.append(f"UNREADABLE: {path.relative_to(BASE)}（{type(exc).__name__}）")
        return ""


def _parse_paper(text: str) -> dict:
    title, scope, components, has_phase2 = "（未讀到）", "", [], False
    for line in text.splitlines():
        if line.startswith("# ") and title == "（未讀到）":
            title = line[2:].strip()
        if line.startswith("> ") and not scope:
            scope = line[2:].strip()
        if line.strip().startswith("## Phase-2"):
            has_phase2 = True
        if line.startswith("| ") and (
            "— safety gate" in line
            or "— cross-domain" in line
            or "— contract synthesis" in line
        ):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4:
                components.append(
                    {
                        "component": cells[0],
                        "role": cells[1],
                        "status": cells[2],
                        "evidence": cells[3],
                    }
                )
    return {
        "title": title,
        "scope": scope,
        "components": components,
        "has_phase2_roadmap": has_phase2,
    }


def load_all() -> dict:
    errors: list[str] = []

    merged = _read_json(SHOWCASE / "skillevolve_graph.json", errors)
    graphify_raw = _read_json(GRAPHIFY / "graph.json", errors)
    report = _read_text(GRAPHIFY / "GRAPH_REPORT.md", errors)
    paper_text = _read_text(BASE / "paper/skillevolve-sg.md", errors)

    exp = {name: _read_json(BASE / rel, errors) for name, rel in EXP_FILES.items()}

    graph_html = GRAPHIFY / "graph.html"
    module_html = SHOWCASE / "module_map.html"

    return {
        "merged_graph": merged,
        "graphify_raw": graphify_raw,
        "report": report,
        "paper": _parse_paper(paper_text)
        if paper_text
        else {
            "title": "（未讀到）",
            "scope": "",
            "components": [],
            "has_phase2_roadmap": False,
        },
        "paper_text": paper_text,
        "exp": exp,
        "graph_html_path": graph_html if graph_html.exists() else None,
        "module_html_path": module_html if module_html.exists() else None,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# 小工具（視圖共用）
# ---------------------------------------------------------------------------


def mean_std(value) -> str:
    """把 {"mean":x,"std":y} 或純量格式化成字串；缺值回 MISSING。"""
    if isinstance(value, dict) and "mean" in value:
        std = value.get("std")
        if std is None:
            return f"{value['mean']:.4g}"
        return f"{value['mean']:.4g} ± {std:.3g}"
    if isinstance(value, (int, float)):
        return f"{value:.4g}"
    return "MISSING"


def pct(value) -> str:
    if isinstance(value, (int, float)):
        return f"{value * 100:.1f}%"
    return "MISSING"


def section(text: str, heading: str) -> str:
    """取出 Markdown 中某個 '## ' 標題到下一個 '## ' 之間的內容。"""
    if not text:
        return ""
    lines = text.splitlines()
    out, capture = [], False
    for line in lines:
        if line.startswith("## "):
            if capture:
                break
            capture = line[3:].strip().startswith(heading)
            continue
        if capture:
            out.append(line)
    return "\n".join(out).strip()
