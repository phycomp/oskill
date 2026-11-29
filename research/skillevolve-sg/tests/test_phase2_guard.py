import io, contextlib, unittest

class TestPhase2Guard(unittest.TestCase):
    def test_import_does_not_run_experiment(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            import experiments.skillevolve_sg_phase2 as phase2
        self.assertEqual(buf.getvalue(), "")

    def test_phase2_exposes_criteria(self):
        import experiments.skillevolve_sg_phase2 as phase2
        self.assertGreaterEqual(phase2.MIN_LINEAGES, 3)
        self.assertGreaterEqual(phase2.MIN_SEEDS, 5)
        self.assertIn("real_model_endpoint", phase2.REQUIRED_CONFIG)
