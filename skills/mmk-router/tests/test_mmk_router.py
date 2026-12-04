from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"

def test_mmk_router_frontmatter_and_domain():
    text = SKILL.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    assert "name: mmk-router" in text
    assert "description:" in text
    assert "Use when" in text
    assert "呈現成果" in text
    assert "model marketing" in text
    assert "Model Marketing Router" in text

def test_mmk_router_guardrails_and_ssot():
    text = SKILL.read_text(encoding="utf-8")
    assert "CAUTION AS3" in text
    assert "不讀 secret" in text or "不輸出 secret" in text
    assert "不修改 allow-list" in text or "不修改 router" in text
    assert "SSOT" in text
    assert "~/oskill/skills/mmk-router" in text
    assert "no actual profit" in text
