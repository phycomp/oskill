"""evolve.py CLI 的端到端測試。

暫存檔一律放 ~/temp（全域鐵律），不用 /tmp。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVOLVE = Path(__file__).resolve().parents[1] / "evolve.py"


class EvolveCliTest(unittest.TestCase):
    def setUp(self) -> None:
        (Path.home() / "temp").mkdir(exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="evolve-test-", dir=Path.home() / "temp"))
        self.env = dict(os.environ)
        self.env.update({
            "EVOLVE_RUNS": str(self.tmp / "runs"),
            "EVOLVE_LEDGER": str(self.tmp / "results.tsv"),
            "EVOLVE_TRACE": str(self.tmp / "trace.jsonl"),
            "EVOLVE_PROPOSALS": str(self.tmp / "proposals"),
        })
        self.skill = self.tmp / "fake-skill"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_text("# fake skill\n", encoding="utf-8")
        (self.skill / "notes.md").write_text("x" * 100, encoding="utf-8")
        self.cases = self.tmp / "cases.json"
        self.cases.write_text(json.dumps({"cases": [
            {"case_id": "d01", "layer": "diagnosis", "prompt": "p1",
             "assertions": [{"kind": "contains", "text": "YES"}]},
            {"case_id": "v01", "layer": "validation", "prompt": "p2",
             "assertions": [{"kind": "contains", "text": "YES"}]},
            {"case_id": "h01", "layer": "holdout", "prompt": "p3",
             "assertions": [{"kind": "contains", "text": "YES"}]},
        ]}, ensure_ascii=False), encoding="utf-8")

    def tearDown(self) -> None:
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ------------------------------------------------------------------ helpers
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(EVOLVE), *args],
            capture_output=True, text=True, env=self.env,
        )

    def responses(self, name: str, mapping: dict[str, str]) -> Path:
        path = self.tmp / f"{name}.jsonl"
        path.write_text(
            "".join(json.dumps({"case_id": k, "response": v}, ensure_ascii=False) + "\n"
                    for k, v in mapping.items()),
            encoding="utf-8",
        )
        return path

    def init_run(self, name: str = "r1") -> None:
        r = self.run_cli("init", "--name", name, "--skill", str(self.skill),
                         "--cases", str(self.cases))
        self.assertEqual(r.returncode, 0, r.stderr)

    def ledger_rows(self) -> list[str]:
        ledger = self.tmp / "results.tsv"
        return ledger.read_text(encoding="utf-8").splitlines()[1:]

    # ------------------------------------------------------------------ tests
    def test_keep_flow(self) -> None:
        self.init_run()
        self.assertEqual(self.run_cli("hypothesize", "--run", "r1", "--text", "h").returncode, 0)
        parent = self.responses("p", {"d01": "NO", "v01": "NO", "h01": "YES"})
        child = self.responses("c", {"d01": "YES", "v01": "YES", "h01": "YES"})
        self.assertEqual(self.run_cli("score", "--run", "r1", "--arm", "parent",
                                      "--responses", str(parent)).returncode, 0)
        self.assertEqual(self.run_cli("score", "--run", "r1", "--arm", "child",
                                      "--responses", str(child)).returncode, 0)
        r = self.run_cli("decide", "--run", "r1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("keep", r.stdout)
        row = self.ledger_rows()[0]
        self.assertIn("keep", row)
        self.assertIn("+0.666667", row)

    def test_holdout_negative_forces_revert(self) -> None:
        self.init_run()
        self.run_cli("hypothesize", "--run", "r1", "--text", "h")
        parent = self.responses("p", {"d01": "NO", "v01": "NO", "h01": "YES"})
        child = self.responses("c", {"d01": "YES", "v01": "YES", "h01": "NO"})
        self.run_cli("score", "--run", "r1", "--arm", "parent", "--responses", str(parent))
        self.run_cli("score", "--run", "r1", "--arm", "child", "--responses", str(child))
        r = self.run_cli("decide", "--run", "r1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("revert", r.stdout)
        self.assertIn("holdout", r.stdout)

    def test_decide_requires_hypothesis(self) -> None:
        self.init_run()
        parent = self.responses("p", {"d01": "NO", "v01": "NO", "h01": "YES"})
        child = self.responses("c", {"d01": "YES", "v01": "YES", "h01": "YES"})
        self.run_cli("score", "--run", "r1", "--arm", "parent", "--responses", str(parent))
        self.run_cli("score", "--run", "r1", "--arm", "child", "--responses", str(child))
        r = self.run_cli("decide", "--run", "r1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("hypothesize", r.stderr)

    def test_apply_requires_audit_approve(self) -> None:
        self.init_run()
        self.run_cli("hypothesize", "--run", "r1", "--text", "h")
        parent = self.responses("p", {"d01": "NO", "v01": "NO", "h01": "YES"})
        child = self.responses("c", {"d01": "YES", "v01": "YES", "h01": "YES"})
        self.run_cli("score", "--run", "r1", "--arm", "parent", "--responses", str(parent))
        self.run_cli("score", "--run", "r1", "--arm", "child", "--responses", str(child))
        self.run_cli("decide", "--run", "r1")

        audit = self.tmp / "audit.md"
        audit.write_text("VERDICT: CAUTION\n", encoding="utf-8")
        r = self.run_cli("apply", "--run", "r1", "--audit-report", str(audit), "--yes")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("APPROVE", r.stderr)

        child = self.tmp / "runs" / "r1" / "child"
        (child / "SKILL.md").write_text("# fake skill v2\n", encoding="utf-8")
        audit.write_text("VERDICT: APPROVE\n", encoding="utf-8")
        r = self.run_cli("apply", "--run", "r1", "--audit-report", str(audit))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dry-run", r.stdout)
        self.assertTrue((self.skill / "SKILL.md").exists())

    def test_init_rejects_non_skill_dir(self) -> None:
        r = self.run_cli("init", "--name", "r1", "--skill", str(self.tmp),
                         "--cases", str(self.cases))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SKILL.md", r.stderr)


if __name__ == "__main__":
    unittest.main()
