#!/usr/bin/env python3
"""Rename contract: thesis-writing -> thesis-evolve."""

from pathlib import Path

ROOT = Path.home() / ".agents" / "skills"
NEW = ROOT / "thesis-evolve"
OLD = ROOT / "thesis-writing"
ALLOW = Path.home() / ".config" / "skill-timer" / "self-developed.list"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    check(NEW.is_dir(), f"missing new skill dir: {NEW}")
    sk = NEW / "SKILL.md"
    check(sk.is_file(), "missing new SKILL.md")
    text = sk.read_text(encoding="utf-8")
    check("name: thesis-evolve" in text, "frontmatter name not renamed")
    check("name: thesis-writing" not in text, "old name remains in frontmatter")
    for rel in (
        "evals/evals.json",
        "references/prompt-templates.md",
        "tests/baseline-notes.md",
        "test-prompts.json",
    ):
        check((NEW / rel).is_file(), f"missing bundled file after rename: {rel}")
    check(not OLD.exists(), "old skill dir still exists")

    allow = ALLOW.read_text(encoding="utf-8").splitlines()
    check("thesis-evolve" in allow, "allow-list missing new name")
    check("thesis-writing" not in allow, "allow-list still has old name")

    for rel in (
        "meta-evolve/SKILL.md",
        "meta-evolve/evals/evals.json",
        "meta-evolve/tests/baseline-notes.md",
    ):
        p = Path.home() / ".agents" / "skills" / rel
        if p.is_file():
            check(
                "thesis-writing" not in p.read_text(encoding="utf-8"),
                f"stale old-name reference: {rel}",
            )
    print("RENAME CONTRACT PASS")


if __name__ == "__main__":
    main()
