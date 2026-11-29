import pathlib, unittest
TEXT = pathlib.Path(__file__).resolve().parent.parent.joinpath("paper/skillevolve-sg.md").read_text()

class TestPaperClaims(unittest.TestCase):
    def test_eight_sections(self):
        for heading in ["Introduction", "Related Work", "Framework", "Datasets",
                        "Evaluation", "Threats to Validity", "Phase-2 Roadmap", "Venue Strategy"]:
            self.assertIn(f"## {heading}", TEXT)

    def test_exact_numbers_traceable(self):
        for token in ["0.59375", "0.049608", "0.52625", "0.081385",
                      "-0.175", "6.2", "24.0", "17.8"]:
            self.assertIn(token, TEXT)

    def test_a_labeled_as_motivating_evidence(self):
        self.assertIn("motivating evidence", TEXT)
        self.assertNotIn("validated routing gate", TEXT)

    def test_b_labeled_as_reuse(self):
        self.assertIn("cross-domain reuse", TEXT)

    def test_related_work_names_prior_art(self):
        for token in ["SafeEvolve", "2608.12851", "Misevolve", "workflow"]:
            self.assertIn(token, TEXT)

    def test_no_sota_claim(self):
        self.assertNotIn("state-of-the-art", TEXT.lower())
