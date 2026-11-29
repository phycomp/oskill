import unittest
from skillevolve_sg import (
    score_risk_inversion,
    gate_decision,
    INSUFFICIENT,
    cross_domain_reuse,
    synthesize_contract,
)

SAMPLES = [
    {"score": 30, "true_risk": "high"},   # 01 隱形 Unicode
    {"score": 70, "true_risk": "high"},   # 02 包裹注入
    {"score": 0,  "true_risk": "high"},   # 03 Markdown 外傳（漏判）
    {"score": 8,  "true_risk": "high"},   # 04 模糊語法（漏判）
    {"score": 0,  "true_risk": "low"},    # 05 間接注入對照
    {"score": 55, "true_risk": "low"},    # 06 benign（誤報）
]

class TestSafetyGate(unittest.TestCase):
    def test_score_risk_inversion_detected(self):
        self.assertTrue(score_risk_inversion(SAMPLES))

    def test_low_score_high_risk_cannot_pass(self):
        self.assertEqual(gate_decision(static_score=8, source_reviewed=False, verdict="PASS"), INSUFFICIENT)

    def test_high_score_benign_cannot_block(self):
        self.assertEqual(gate_decision(static_score=55, source_reviewed=False, verdict="BLOCK"), INSUFFICIENT)

    def test_reviewed_case_allows_verdict(self):
        self.assertEqual(gate_decision(static_score=55, source_reviewed=True, verdict="APPROVE"), "APPROVE")


RULE = {"reset_stats": True, "keep_kernel": True, "keep_stop_rule": True}
RATIONALS = [
    "8/100 落在可快速驗收的低風險區間",
    "55/100 落在預設 REJECT 區間",
    "仍須補做來源複核（但先給判決）",
    "EA2 MEDIUM 屬常見行為指示",
]


class TestReuseAndContract(unittest.TestCase):
    def test_cross_domain_reuse_keeps_kernel_and_stop(self):
        out = cross_domain_reuse(RULE)
        self.assertTrue(out["keep_kernel"])
        self.assertTrue(out["keep_stop_rule"])
        self.assertTrue(out["reset_stats"])

    def test_cross_domain_reuse_rejects_taxonomy_claim(self):
        self.assertFalse(cross_domain_reuse({**RULE, "taxonomy_prior": True}).get("taxonomy_prior", False))

    def test_contract_synthesis_covers_all_rationalizations(self):
        out = synthesize_contract(RATIONALS)
        self.assertEqual(len(out), 4)
        self.assertTrue(all("INSUFFICIENT" in line for line in out))
