"""RED/GREEN：sci-router v2.0.0 須為純 goal→hook router。"""

import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"


def main():
    text = SKILL.read_text(encoding="utf-8")
    checks = [
        ("version 2.0.0", 'version: "2.0.0"' in text),
        ("goal→hook 對照表", "Goal → Hook" in text),
        ("S1–S7 全文已移除", "S1 — file discovery" not in text),
    ]
    failed = []
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}")
        if not ok:
            failed.append(name)
    if failed:
        print(f"RED: {len(failed)} check(s) failed")
        return 1
    print("GREEN: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
