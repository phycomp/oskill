import json, pathlib, unittest, sqlite3
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT = (ROOT / "paper/datasets.md").read_text()

class TestDatasetsManifest(unittest.TestCase):
    def test_all_six_red_team_samples_listed(self):
        for p in sorted((ROOT / "../skill-security-lab/red-team").glob("*/SKILL.md")):
            self.assertIn(p.parent.name, TEXT)

    def test_track1_case_counts_listed(self):
        for name, count in [("cases-audit-gate.json", 8), ("cases-audit-gate-hard.json", 8),
                            ("cases-audit-gate-routing-quality.json", 6),
                            ("cases-qbit-gate.json", 8), ("cases-rev-skill.json", 10)]:
            self.assertIn(f"{name}: {count}", TEXT)

    def test_dag_node_count_listed(self):
        db = sqlite3.connect(ROOT / "track1/audit-gate-evolution.db")
        n = db.execute("select count(*) from nodes").fetchone()[0]
        self.assertIn(f"{n} nodes", TEXT)

    def test_exact_json_numbers_listed(self):
        hop = json.loads((ROOT / "experiments/hop_efficiency.json").read_text())
        tr = json.loads((ROOT / "experiments/transfer_distill.json").read_text())
        for token in [str(hop["aggregate"]["ahme"]["final_U"]["mean"]),
                      str(hop["aggregate"]["fixed_s"]["final_U"]["mean"]),
                      str(hop["verdict"]["K_target_saved_by_ahme"]),
                      str(tr["aggregate"]["ahme"]["K_D"]["mean"]),
                      str(tr["aggregate"]["fixed_s"]["K_D"]["mean"])]:
            self.assertIn(token, TEXT)
