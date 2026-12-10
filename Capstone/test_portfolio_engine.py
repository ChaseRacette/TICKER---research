"""Known-answer and edge-case tests for the Racette portfolio engine."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "Project 2"))

from portfolio_engine import SLEEVES, evaluate, expected_return  # noqa: E402


def identity_correlations():
    """Return an identity matrix so the volatility case is hand-checkable."""
    return {
        left: {right: 1.0 if left == right else 0.0 for right in SLEEVES}
        for left in SLEEVES
    }


class PortfolioEngineKnownAnswerTests(unittest.TestCase):
    def setUp(self):
        self.weights = {
            "Treasury reserve": 0.05,
            "Investment-grade bonds": 0.10,
            "Global equity index": 0.80,
            "Private credit proxy": 0.00,
            "Listed infrastructure": 0.05,
        }
        self.estimates = {
            "Treasury reserve": {"expected_return": 0.02, "volatility": 0.01},
            "Investment-grade bonds": {"expected_return": 0.04, "volatility": 0.05},
            "Global equity index": {"expected_return": 0.10, "volatility": 0.10},
            "Private credit proxy": {"expected_return": 0.08, "volatility": 0.12},
            "Listed infrastructure": {"expected_return": 0.06, "volatility": 0.08},
        }

    def test_known_answer_return_and_complete_mandate_pass(self):
        """Hand calculation: .05*.02 + .10*.04 + .80*.10 + .05*.06 = 8.80%."""
        correlations = identity_correlations()
        result = evaluate(self.weights, self.estimates, correlations)

        self.assertAlmostEqual(expected_return(self.weights, self.estimates), 0.088, places=12)
        self.assertAlmostEqual(result["expected_return"], 0.088, places=12)
        self.assertEqual(result["verdict"], "pass")
        objective_check = next(check for check in result["checks"] if "CPI + 5%" in check[0])
        self.assertTrue(objective_check[2])

    def test_below_objective_is_a_mandate_fail_not_a_false_pass(self):
        """A portfolio can meet weight and risk limits yet fail its return objective."""
        low_return_estimates = {
            sleeve: {**values, "expected_return": values["expected_return"] - 0.03}
            for sleeve, values in self.estimates.items()
        }
        result = evaluate(self.weights, low_return_estimates, identity_correlations())

        self.assertAlmostEqual(result["expected_return"], 0.058, places=12)
        self.assertEqual(result["verdict"], "fail")
        objective_check = next(check for check in result["checks"] if "CPI + 5%" in check[0])
        self.assertFalse(objective_check[2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
