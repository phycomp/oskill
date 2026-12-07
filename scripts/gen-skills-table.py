#!/usr/bin/env python3
"""Regenerate SKILLS.md table from the portable mount list + skill frontmatter.

Usage: python3 scripts/gen-skills-table.py [repo_dir]
"""
import re
import sys
from pathlib import Path


def parse_frontmatter(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    raw = m.group(1)
    data = {}
    key = None
    for line in raw.splitlines():
        if re.match(r"^[A-Za-z_][\w-]*:\s*", line):
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip()
            data[key] = "" if val in (">", "|", ">-", "|-", ">+", "|+") else val
        elif key and line.startswith(("  ", "\t")):
            data[key] = (data.get(key, "") + " " + line.strip()).strip()
    return data, text


def clean(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return re.sub(r"\s+", " ", value).strip()


def main(repo: Path, listfile: Path):
    names = [n.strip() for n in listfile.read_text(encoding="utf-8").splitlines() if n.strip()]
    rows = []
    for i, name in enumerate(names, 1):
        fm, _ = parse_frontmatter(repo / "skills" / name / "SKILL.md")
        desc = clean(fm.get("description", ""))[:110]
        ver = clean(fm.get("version", "")) or "(none)"
        rows.append(f"| {i} | `{name}` | {ver} | {desc} |")

    skills_md = repo / "SKILLS.md"
    text = skills_md.read_text(encoding="utf-8")
    header, sep, rest = text.partition("## 清單（")
    if not sep:
        raise SystemExit("找不到清單標題")
    tail = rest.split("\n---\n", 1)[1]
    new = (
        header
        + f"## 清單（{len(names)}）\n\n"
        + "| # | 技能 ID | 版本 | 用途 |\n|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\n---\n"
        + tail
    )
    skills_md.write_text(new, encoding="utf-8")
    print(f"rows={len(rows)} -> {skills_md}")


if __name__ == "__main__":
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    main(repo, repo / "self-developed.list")
