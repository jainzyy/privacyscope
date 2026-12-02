"""Unit tests for PrivacyScope DS-PSI scoring engine."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scoring_engine import (
    compute_all_profiles,
    compute_ds_psi,
    extract_profile_scores,
    load_framework,
    run_sensitivity_analysis,
    simulate_toggled_scores,
)


class TestScoringEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.framework = load_framework()

    def test_framework_structure(self) -> None:
        indicators = self.framework["indicators"]
        dimensions = self.framework["dimensions"]
        self.assertEqual(len(indicators), 30, "Must contain exactly 30 indicators")
        self.assertEqual(len(dimensions), 8, "Must contain exactly 8 dimensions")
        self.assertEqual(sum(i["weight"] for i in indicators), 100)
        self.assertEqual(sum(d["weight"] for d in dimensions), 100)
        for dim in dimensions:
            dim_sum = sum(i["weight"] for i in indicators if i["dimension_id"] == dim["id"])
            self.assertEqual(dim_sum, dim["weight"], f"Dimension {dim['id']} weight mismatch")

    def test_missing_evidence_exclusion(self) -> None:
        inds = self.framework["indicators"][:2]
        scores = {inds[0]["id"]: 5, inds[1]["id"]: None}
        res = compute_ds_psi(inds, scores)
        self.assertEqual(res["score_5"], 5.0)
        self.assertLess(res["coverage_pct"], 100.0)

    def test_all_profiles_and_uplift(self) -> None:
        summary = compute_all_profiles(self.framework)
        self.assertGreater(summary["signal_hardened"]["score_5"], summary["signal_default"]["score_5"])
        self.assertGreater(summary["whatsapp_hardened"]["score_5"], summary["whatsapp_default"]["score_5"])
        self.assertGreater(summary["whatsapp_uplift_5"], summary["signal_uplift_5"])

    def test_simulator_respects_architecture_boundary(self) -> None:
        all_toggles = {t["id"] for t in self.framework["toggles"] if t["platform"] == "whatsapp"}
        sim_scores = simulate_toggled_scores(self.framework, "whatsapp", all_toggles)
        default_scores = extract_profile_scores(self.framework["indicators"], "whatsapp", "default")
        # T01 and D03 are non-configurable architecture/policy indicators
        self.assertEqual(sim_scores["T01"], default_scores["T01"])
        self.assertEqual(sim_scores["D03"], default_scores["D03"])

    def test_sensitivity_analysis(self) -> None:
        rows = run_sensitivity_analysis(self.framework)
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(row["default_leader"], "Signal")
            self.assertEqual(row["hardened_leader"], "Signal")


if __name__ == "__main__":
    unittest.main()
