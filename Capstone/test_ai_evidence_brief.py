"""Offline tests for the GenAI output guard; no network or API key required."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


PROJECT_TWO = Path(__file__).resolve().parents[1] / "Project 2"
sys.path.insert(0, str(PROJECT_TWO))
from ai_evidence_brief import AIEvidenceError, committee_readiness, latest_10k_excerpts, validate_brief  # noqa: E402


PASSING_RERUN = {
    "passes": True,
    "global_equity_pass": True,
    "return_pass": True,
    "volatility_pass": True,
}


SOURCE = {
    "excerpt": "Competition in our industry could reduce demand for our products and services. "
    "Our liquidity depends on cash generated from operations and could decline during adverse conditions.",
    "filing_date": "2026-01-31",
    "filing_url": "https://www.sec.gov/example",
    "candidates": {
        "S1": "Competition in our industry could reduce demand for our products and services.",
        "S2": "Our liquidity depends on cash generated from operations and could decline during adverse conditions.",
    },
}


class EvidenceBriefGuardTests(unittest.TestCase):
    def test_handles_sec_heading_with_split_risk_word(self):
        """Microsoft's SEC text renders the Item 1A heading as 'RIS K FACTORS'."""
        submissions = {
            "filings": {"recent": {
                "form": ["10-K"],
                "accessionNumber": ["0000000000-26-000001"],
                "primaryDocument": ["example.htm"],
                "filingDate": ["2026-07-29"],
            }}
        }
        filing_text = (
            "PART I ITEM 1A. RIS K FACTORS "
            "Competition could adversely affect demand for the company's services and financial results. "
            "Cybersecurity incidents may expose confidential information and disrupt operations. "
            "Changes in regulation could adversely affect the company's operations and future growth. "
            "Supply disruptions could adversely affect the availability of important services and components. "
            "Economic conditions may reduce customer demand and adversely affect revenue growth. "
            "Dependence on third parties could expose the company to operational disruption and financial loss. "
            "Technology changes may require substantial investment and could affect competitive performance. "
            "ITEM 1B. UNRESOLVED STAFF COMMENTS"
        )
        with patch("ai_evidence_brief._get_json", return_value=submissions), patch(
            "ai_evidence_brief._get_text", return_value=filing_text
        ):
            source = latest_10k_excerpts("789019")

        self.assertEqual(source["filing_date"], "2026-07-29")
        self.assertGreaterEqual(len(source["excerpt"]), 500)
        self.assertGreaterEqual(len(source["candidates"]), 1)

    def test_skips_short_table_of_contents_heading_for_spaced_heading(self):
        """A short contents entry must not beat a later, substantive Item 1A section."""
        submissions = {
            "filings": {"recent": {
                "form": ["10-K"],
                "accessionNumber": ["0000000000-26-000001"],
                "primaryDocument": ["example.htm"],
                "filingDate": ["2026-07-29"],
            }}
        }
        filing_text = (
            "INDEX ITEM 1A. RISK FACTORS ITEM 1B. UNRESOLVED STAFF COMMENTS "
            "PART I ITEM 1 A - R I S K F A C T O R S "
            "Competition could adversely affect demand for the company's services and financial results. "
            "Cybersecurity incidents may expose confidential information and disrupt operations. "
            "Changes in regulation could adversely affect the company's operations and future growth. "
            "Supply disruptions could adversely affect the availability of important services and components. "
            "Economic conditions may reduce customer demand and adversely affect revenue growth. "
            "Dependence on third parties could expose the company to operational disruption and financial loss. "
            "Technology changes may require substantial investment and could affect competitive performance. "
            "ITEM 1B. UNRESOLVED STAFF COMMENTS"
        )
        with patch("ai_evidence_brief._get_json", return_value=submissions), patch(
            "ai_evidence_brief._get_text", return_value=filing_text
        ):
            source = latest_10k_excerpts("789019")

        self.assertIn("Competition could adversely affect demand", source["excerpt"])
        self.assertNotIn("INDEX ITEM 1A", source["excerpt"])

    def test_accepts_json_that_selects_a_code_supplied_filing_sentence(self):
        raw = json.dumps({
            "ticker_specific_assessment": "The issuer has a code-approved screen and the supplied filing sentence identifies competition as a relevant monitoring concern. The stated long horizon and capped single-stock sleeve frame that risk rather than remove it. The final decision remains subject to the cited portfolio-fit review.",
            "risk_summary": "Competition could affect demand, so it deserves monitoring.",
            "portfolio_fit_explanation": "The stated long investment horizon and medium-high growth preference can accommodate monitored single-stock risk within the 5% capped sleeve. The deterministic screen still requires a separate portfolio rerun before any change is implemented.",
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_implication": "monitor",
            "confidence": "medium",
            "evidence": [{
                "claim": "The filing identifies competition as a demand risk.",
                "source_id": "S1",
            }, {
                "claim": "The filing identifies operating cash generation as a liquidity risk.",
                "source_id": "S2",
            }],
        })
        brief = validate_brief(raw, SOURCE)
        self.assertEqual(brief["portfolio_implication"], "monitor")

    def test_rejects_an_unsupplied_evidence_source(self):
        raw = json.dumps({
            "ticker_specific_assessment": "This deliberately invalid example is long enough to meet the basic length guard while its evidence source remains invented and must therefore be rejected by the code before it can affect committee readiness.",
            "risk_summary": "An invented risk.",
            "portfolio_fit_explanation": "Unsupported.",
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_implication": "monitor",
            "confidence": "low",
            "evidence": [{"claim": "Unsupported.", "source_id": "S999"}],
        })
        with self.assertRaises(AIEvidenceError):
            validate_brief(raw, SOURCE)

    def test_rejects_claim_that_filing_must_confirm_the_code_enforced_cap(self):
        raw = json.dumps({
            "ticker_specific_assessment": "The issuer is discussed through the available filing evidence and deterministic portfolio screen. The application provides the relevant policy limits, while the filing provides qualitative company risk context. The screen remains subject to the cited review process.",
            "risk_summary": "Competition could affect demand, so it deserves monitoring.",
            "portfolio_fit_explanation": "The filing provides no information on the weight the issuer would occupy in the portfolio, so we cannot confirm whether the satellite position would stay within the 5% limit. A full portfolio run would also be needed for volatility.",
            "portfolio_fit_assessment": "insufficient_evidence",
            "portfolio_implication": "monitor",
            "confidence": "medium",
            "evidence": [{"claim": "Competition is a risk.", "source_id": "S1"}, {"claim": "Liquidity is a risk.", "source_id": "S2"}],
        })
        with self.assertRaises(AIEvidenceError):
            validate_brief(raw, SOURCE)

    def test_rejects_ai_percentage_comparisons_in_the_qualitative_risk_summary(self):
        raw = json.dumps({
            "ticker_specific_assessment": "The issuer has a code-approved screen and the selected filing sentence identifies competition as a monitoring concern. The investment policy retains the diversified core while considering a capped satellite. The final screen remains subject to the validated portfolio rerun and cited review.",
            "risk_summary": "The stock's 26.6% volatility is higher than the portfolio result.",
            "portfolio_fit_explanation": "The code-enforced 5% satellite cap is satisfied. The separate portfolio rerun, rather than the company filing, tests whether the total portfolio remains within the stated volatility policy.",
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_implication": "monitor",
            "confidence": "medium",
            "evidence": [{"claim": "Competition is a monitoring risk.", "source_id": "S1"}],
        })
        with self.assertRaises(AIEvidenceError):
            validate_brief(raw, SOURCE)

    def test_rejects_a_non_substantive_section_heading_as_evidence(self):
        heading_source = {**SOURCE, "candidates": {"S1": "Quantitative and Qualitative Disclosures about Market Risk 37 8."}}
        raw = json.dumps({
            "ticker_specific_assessment": "The issuer has a code-approved screen and the selected filing evidence is considered alongside the portfolio policy. The portfolio retains a diversified core while considering the capped satellite. The final result stays subject to the validated rerun and review controls.",
            "risk_summary": "Market conditions warrant monitoring.",
            "portfolio_fit_explanation": "The code-enforced 5% satellite cap is satisfied. The separate portfolio rerun, rather than the company filing, tests whether the total portfolio remains within the stated volatility policy.",
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_implication": "monitor",
            "confidence": "medium",
            "evidence": [{"claim": "Market risk is discussed.", "source_id": "S1"}, {"claim": "Liquidity is discussed.", "source_id": "S2"}],
        })
        with self.assertRaises(AIEvidenceError):
            validate_brief(raw, heading_source)

    def test_missing_ai_brief_blocks_an_otherwise_approved_screen(self):
        signal = {"action": "APPROVE", "maximum_direct_weight": 0.05}
        readiness = committee_readiness(signal, None)
        self.assertEqual(readiness["status"], "WATCH_DEFER")
        self.assertEqual(readiness["allowed_weight"], 0.0)

    def test_fit_assessment_releases_only_an_approved_screen(self):
        signal = {"action": "APPROVE", "maximum_direct_weight": 0.05}
        brief = {
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_fit_explanation": "The long investment horizon and medium-high growth preference fit a monitored 5% satellite sleeve. The 15% total-portfolio volatility ceiling still requires a separate code-based portfolio rerun before implementation.",
        }
        readiness = committee_readiness(signal, brief, PASSING_RERUN)
        self.assertEqual(readiness["status"], "APPROVE")
        self.assertEqual(readiness["allowed_weight"], 0.05)

    def test_nonfit_assessment_prints_the_specific_policy_reason(self):
        signal = {"action": "APPROVE", "maximum_direct_weight": 0.05}
        brief = {
            "portfolio_fit_assessment": "does_not_fit_policy",
            "portfolio_fit_explanation": "The stated 25% drawdown review trigger conflicts with the cited history of deeper losses. That comparison is based on the available completed-month history and should be reviewed before considering a satellite allocation.",
        }
        readiness = committee_readiness(signal, brief, PASSING_RERUN)
        self.assertIn("25% drawdown review trigger", readiness["reason"])

    def test_vague_fit_reason_is_not_treated_as_a_valid_deferral_explanation(self):
        signal = {"action": "APPROVE", "maximum_direct_weight": 0.05}
        brief = {"portfolio_fit_assessment": "does_not_fit_policy", "portfolio_fit_explanation": "15% volatility ceiling"}
        readiness = committee_readiness(signal, brief, PASSING_RERUN)
        self.assertIn("too vague", readiness["reason"])

    def test_failed_portfolio_rerun_blocks_an_ai_fit_assessment(self):
        signal = {"action": "APPROVE", "maximum_direct_weight": 0.05}
        brief = {
            "portfolio_fit_assessment": "fits_policy",
            "portfolio_fit_explanation": "The stated long horizon supports a capped satellite after the code rerun. The full policy checks remain the final implementation condition.",
        }
        failed_rerun = {"passes": False, "global_equity_pass": True, "return_pass": True, "volatility_pass": False}
        readiness = committee_readiness(signal, brief, failed_rerun)
        self.assertEqual(readiness["status"], "WATCH_DEFER")
        self.assertIn("volatility", readiness["reason"])


if __name__ == "__main__":
    unittest.main()
