#!/usr/bin/env python3
"""Trigger and language rules: 論文/草稿 + 繁體中文 + 分析草稿→寫作論文。"""

from pathlib import Path

SKILL = Path.home() / ".agents" / "skills" / "thesis-evolve" / "SKILL.md"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    text = SKILL.read_text(encoding="utf-8")
    lines = text.splitlines()
    frontmatter = "\n".join(lines[1 : lines.index("---", 1)])
    body = "\n".join(lines[lines.index("---", 1) + 1 :])

    # 1. frontmatter 觸發詞
    for term in ("論文", "草稿", "分析草稿內容", "寫作論文"):
        check(term in frontmatter, f"description 缺少觸發詞: {term}")

    # 2. 繁體中文硬規則
    check("繁體中文" in body, "缺少繁體中文硬規則")
    check("正體中文" in body, "繁體中文硬規則未標正體")
    check("簡體中文" in body, "未明確不使用簡體中文")
    check("優先" in body, "未說明優先於 child skill 書寫語言")

    # 3. 分析草稿內容 → 寫作論文 的編排規則
    check("分析草稿" in body, "缺少分析草稿的規則")
    check("寫作論文" in body, "缺少寫作論文的規則")
    check("claim-evidence map" in body, "分析草稿規則未接上 SSOT")

    print("OK: thesis-evolve 觸發與語言規則齊備")


if __name__ == "__main__":
    main()
