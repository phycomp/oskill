#!/usr/bin/env python3
"""Generate a Mermaid mindmap from a topic's subtopics and references.

Usage:
  python gen_mindmap.py <topic_dir> [--output mindmap.md] [--format mermaid|json]

Only generates when --export flag is set (conditional export).
"""

import argparse, json, sys
from pathlib import Path


def collect_subtopics(topic_dir):
    """Collect subtopics from md files in directory."""
    d = Path(topic_dir)
    subtopics = []
    for f in sorted(d.glob("*.md")):
        if f.name.startswith("00_"):
            continue
        if f.name.endswith("_mindmap.md"):
            continue
        # Extract title from first heading
        lines = f.read_text(encoding="utf-8").splitlines()
        title = f.stem
        for line in lines:
            if line.startswith("# "):
                title = line[2:].strip()
                break
        subtopics.append({"file": f.name, "title": title})
    return subtopics


def gen_mermaid(topic, subtopics):
    """Generate Mermaid mindmap syntax."""
    lines = ["```mermaid", "mindmap", f"  root(({topic}))"]
    for st in subtopics:
        lines.append(f"    {st['title']}")
    lines.append("```")
    return "\n".join(lines)


def gen_json(topic, subtopics):
    """Generate JSON mindmap."""
    return json.dumps(
        {"topic": topic, "subtopics": subtopics}, ensure_ascii=False, indent=2
    )


def gen_svg(topic, subtopics):
    """Generate SVG mindmap with radial layout."""
    import math

    n = len(subtopics)
    cx, cy = 400, 300
    r = 200
    # Root node
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">'
    ]
    svg.append(
        f'  <circle cx="{cx}" cy="{cy}" r="40" fill="#4A90D9" stroke="#2C5F8A" stroke-width="2"/>'
    )
    svg.append(
        f'  <text x="{cx}" y="{cy}" text-anchor="middle" dominant-baseline="middle" fill="white" font-size="16" font-weight="bold">{topic}</text>'
    )
    # Subtopic nodes in circle
    for i, st in enumerate(subtopics):
        angle = 2 * math.pi * i / n - math.pi / 2
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        # Edge
        svg.append(
            f'  <line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="#999" stroke-width="1.5"/>'
        )
        # Node
        w = max(80, len(st["title"]) * 10)
        svg.append(
            f'  <rect x="{x - w / 2}" y="{y - 15}" width="{w}" height="30" rx="5" fill="#E8F0FE" stroke="#4A90D9" stroke-width="1"/>'
        )
        svg.append(
            f'  <text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="middle" fill="#333" font-size="12">{st["title"]}</text>'
        )
    svg.append("</svg>")
    return "\n".join(svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic_dir", help="Directory containing topic md files")
    ap.add_argument("--topic", default=None, help="Topic name (default: dir name)")
    ap.add_argument("--output", default=None, help="Output file path")
    ap.add_argument("--format", choices=["mermaid", "json", "svg"], default="mermaid")
    ap.add_argument(
        "--export", action="store_true", help="Actually export (conditional)"
    )
    args = ap.parse_args()

    topic_dir = Path(args.topic_dir)
    topic = args.topic or topic_dir.name
    subtopics = collect_subtopics(topic_dir)

    if args.format == "mermaid":
        content = gen_mermaid(topic, subtopics)
    elif args.format == "json":
        content = gen_json(topic, subtopics)
    else:
        content = gen_svg(topic, subtopics)

    if args.export:
        if args.format == "svg":
            default_ext = ".svg"
        elif args.format == "json":
            default_ext = ".json"
        else:
            default_ext = ".md"
        out = (
            Path(args.output)
            if args.output
            else (topic_dir / f"{topic}_mindmap{default_ext}")
        )
        out.write_text(content, encoding="utf-8")
        print(f"Exported mindmap to {out}")
    else:
        print(content)
        print(f"\n[INFO] Use --export to save. {len(subtopics)} subtopics found.")


if __name__ == "__main__":
    main()
