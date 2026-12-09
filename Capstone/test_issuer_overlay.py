"""Known-answer tests for the Project 1 to Project 2 issuer interface."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "Project 2"))

from issuer_overlay import IssuerSignalError, issuer_overlay_decision, load_issuer_signal  # noqa: E402


class IssuerOverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.signal = load_issuer_signal(PROJECT_ROOT / "Capstone" / "issuer_signal.json")

    def test_current_watch_defer_signal_has_no_active_risk_budget(self):
        decision = issuer_overlay_decision(self.signal)
        self.assertEqual(self.signal["action"], "WATCH_DEFER")
        self.assertEqual(decision["status"], "NO ACTIVE-RISK BUDGET FOR MSFT")
        self.assertEqual(decision["allowed_weight"], 0.0)

    def test_approved_five_percent_signal_still_needs_all_gates_to_pass(self):
        approved = deepcopy(self.signal)
        approved["action"] = "APPROVE"
        approved["maximum_direct_weight"] = 0.05
        decision = issuer_overlay_decision(approved)
        self.assertEqual(decision["status"], "NO ACTIVE-RISK BUDGET FOR MSFT")
        self.assertEqual(decision["allowed_weight"], 0.0)

    def test_approved_five_percent_signal_with_all_gates_passed_requires_rerun(self):
        approved = deepcopy(self.signal)
        approved["action"] = "APPROVE"
        approved["maximum_direct_weight"] = 0.05
        for gate in approved["evidence_gates"].values():
            gate["status"] = "PASS"
        decision = issuer_overlay_decision(approved)
        self.assertEqual(decision["status"], "ACTIVE-RISK BUDGET AVAILABLE — PORTFOLIO RERUN REQUIRED")
        self.assertEqual(decision["allowed_weight"], 0.05)

    def test_watch_defer_cannot_carry_a_nonzero_weight(self):
        signal_path = PROJECT_ROOT / "Capstone" / "issuer_signal.json"
        payload = signal_path.read_text(encoding="utf-8").replace(
            '"maximum_direct_weight": 0.0', '"maximum_direct_weight": 0.05'
        )
        temporary_path = PROJECT_ROOT / "Capstone" / ".temporary-invalid-signal.json"
        try:
            temporary_path.write_text(payload, encoding="utf-8")
            with self.assertRaises(IssuerSignalError):
                load_issuer_signal(temporary_path)
        finally:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
