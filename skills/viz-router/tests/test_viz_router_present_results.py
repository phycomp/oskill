from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"

def test_viz_router_trigger_present_results():
    text = SKILL.read_text(encoding="utf-8")
    assert "呈現成果" in text
    assert '"呈現成果"' in text or "「呈現成果」" in text

def test_viz_router_hooks_mmk_router_with_caution_as3():
    text = SKILL.read_text(encoding="utf-8")
    assert "mmk-router" in text
    assert "model marketing" in text
    assert "CAUTION AS3" in text
    assert "不讀 secret" in text
    assert "不輸出 secret" in text
    assert "不修改 allow-list" in text
    assert "不修改 router" in text
