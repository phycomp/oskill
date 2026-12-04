#!/usr/bin/env python3
"""技能進化科研寫作草稿：主要論文貢獻 + 與其它參考論文的作法比較。"""

from pathlib import Path

SKILL = Path.home() / ".agents" / "skills" / "thesis-evolve" / "SKILL.md"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    text = SKILL.read_text(encoding="utf-8")
    lines = text.splitlines()
    fm_end = lines.index("---", 1)
    frontmatter = "\n".join(lines[1:fm_end])
    body = "\n".join(lines[fm_end + 1 :])

    # 1. 觸發詞「技能進化」
    check("技能進化" in frontmatter, "description 缺『技能進化』觸發詞")

    # 2. 必備章節（技能進化科研寫作草稿）
    marker = "## 技能進化科研寫作草稿：兩項必備內容"
    check(marker in body, "缺『技能進化科研寫作草稿：兩項必備內容』章節")
    start = body.index(marker)
    end = body.index("## When to Use", start)
    section = body[start:end]

    check("主要論文貢獻" in section, "缺『主要論文貢獻』規則")
    check("與其它參考論文的作法比較" in section, "缺『與其它參考論文的作法比較』規則")
    check(
        "claim-evidence map" in section or "SSOT" in section,
        "兩項未接回 SSOT／claim-evidence map",
    )
    check("不可省略" in section or "必備" in section, "未標明兩項不可省略")
    check("如實標註" in section or "不補假結果" in section, "缺證據不足如實標註規則")

    # 3. 交付前檢查清單須包含兩項
    v_start = body.index("## Verification")
    v_end = body.index("## Related Skills", v_start)
    verification = body[v_start:v_end]
    check("主要論文貢獻" in verification, "Verification 缺『主要論文貢獻』檢查")
    check(
        "與其它參考論文的作法比較" in verification,
        "Verification 缺『與其它參考論文的作法比較』檢查",
    )

    print("OK: 技能進化科研寫作草稿兩項必備規則齊備")


if __name__ == "__main__":
    main()
