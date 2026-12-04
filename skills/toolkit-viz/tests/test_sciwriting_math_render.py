#!/usr/bin/env python3
"""科研寫作觸發 + 演示工具數學符號正確呈現規則。"""

from pathlib import Path

ROOTS = (
    Path.home() / ".opencode" / "skills" / "toolkit-viz",
    Path.home() / "oskill" / "skills" / "toolkit-viz",
)


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def check_root(root: Path) -> None:
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    fm_end = lines.index("---", 1)
    frontmatter = "\n".join(lines[1:fm_end])
    body = "\n".join(lines[fm_end + 1 :])

    # 1. 觸發詞「科研寫作」須在 description 與 §觸發條件
    check("科研寫作" in frontmatter, f"{root}: description 缺『科研寫作』觸發詞")
    trigger_start = body.index("## 觸發條件")
    trigger_end = body.index("## Streamlit 規則")
    check(
        "科研寫作" in body[trigger_start:trigger_end],
        f"{root}: §觸發條件缺『科研寫作』",
    )

    # 2. 數學符號呈現規則（SSOT.C）
    ssot_c_end = body.index("### D.", body.index("### C."))
    ssot_c = body[body.index("### C.") : ssot_c_end]
    check(
        "$...$" in ssot_c or "`$...$`" in ssot_c, f"{root}: SSOT.C 缺行內數學標記規則"
    )
    check(
        "$$...$$" in ssot_c or "`$...$`" in ssot_c, f"{root}: SSOT.C 缺區塊數學標記規則"
    )
    check("KaTeX" in ssot_c, f"{root}: SSOT.C 缺 KaTeX 渲染來源")
    check("st.markdown" in ssot_c, f"{root}: SSOT.C 缺 st.markdown 渲染路徑")
    check("CDN" in ssot_c, f"{root}: SSOT.C 缺不注入外部 CDN 規則")

    # 3. 明確禁用反斜線數學標記（規則文字中須出現）
    check("\\(" in ssot_c and "\\[" in ssot_c, f"{root}: SSOT.C 未標明不使用 \\( /\\[ ")
    check("不使用" in ssot_c or "禁用" in ssot_c, f"{root}: SSOT.C 缺禁用語")

    # 4. 降級處理
    check("降級" in ssot_c, f"{root}: SSOT.C 缺渲染失敗降級規則")


def main() -> None:
    for root in ROOTS:
        check_root(root)
    print("OK: 科研寫作觸發與數學符號規則齊備（兩份副本）")


if __name__ == "__main__":
    main()
