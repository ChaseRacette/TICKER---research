"""Dated issuer-eligibility handoff from the capstone research component.

This module deliberately separates an issuer research signal from portfolio
construction. A nonzero approval does not trade or alter a portfolio by itself;
it only authorizes a separately reviewed portfolio rerun.
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path


ALLOWED_ACTIONS = {"APPROVE", "WATCH_DEFER", "REJECT"}
GATE_STATUSES = {"PASS", "REVIEW", "FAIL", "PENDING"}
REQUIRED_GATES = (
    "data_integrity",
    "model_validation",
    "valuation_case",
    "monitoring_conditions",
    "portfolio_fit",
)
MAX_SATELLITE_WEIGHT = 0.05


class IssuerSignalError(ValueError):
    """Raised when the cross-component signal is incomplete or inconsistent."""


def load_issuer_signal(path: Path) -> dict:
    """Load and validate the Project 1 to Project 2 issuer handoff."""
    try:
        signal = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise IssuerSignalError(f"Issuer signal not found: {path.name}.") from error
    except json.JSONDecodeError as error:
        raise IssuerSignalError("Issuer signal is not valid JSON.") from error

    required = {
        "schema_version", "issuer", "as_of", "action", "maximum_direct_weight",
        "funding_source", "source_model_version", "evidence_gates", "reversal_trigger", "decision_note",
    }
    missing = sorted(required - signal.keys())
    if missing:
        raise IssuerSignalError("Issuer signal is missing: " + ", ".join(missing) + ".")
    if not isinstance(signal["issuer"], dict) or not signal["issuer"].get("ticker"):
        raise IssuerSignalError("Issuer signal must include an issuer ticker.")
    try:
        date.fromisoformat(signal["as_of"])
    except (TypeError, ValueError) as error:
        raise IssuerSignalError("Issuer signal as_of must use YYYY-MM-DD.") from error
    if signal["action"] not in ALLOWED_ACTIONS:
        raise IssuerSignalError("Issuer signal action must be APPROVE, WATCH_DEFER, or REJECT.")
    try:
        weight = float(signal["maximum_direct_weight"])
    except (TypeError, ValueError) as error:
        raise IssuerSignalError("maximum_direct_weight must be a decimal number.") from error
    if not 0.0 <= weight <= MAX_SATELLITE_WEIGHT:
        raise IssuerSignalError("maximum_direct_weight must be between 0% and 5%.")
    if signal["action"] != "APPROVE" and weight != 0.0:
        raise IssuerSignalError("Only an APPROVE action may authorize a nonzero direct weight.")
    gates = signal["evidence_gates"]
    if not isinstance(gates, dict):
        raise IssuerSignalError("evidence_gates must be an object keyed by gate name.")
    missing_gates = [name for name in REQUIRED_GATES if name not in gates]
    if missing_gates:
        raise IssuerSignalError("Issuer signal is missing gates: " + ", ".join(missing_gates) + ".")
    for name in REQUIRED_GATES:
        gate = gates[name]
        if not isinstance(gate, dict) or gate.get("status") not in GATE_STATUSES or not gate.get("evidence"):
            raise IssuerSignalError(f"Gate {name} needs a valid status and evidence statement.")
    return signal


def issuer_overlay_decision(signal: dict) -> dict:
    """Translate the research gates into an active-risk-budget instruction."""
    allowed_weight = float(signal["maximum_direct_weight"])
    ticker = signal["issuer"]["ticker"]
    gate_statuses = {name: signal["evidence_gates"][name]["status"] for name in REQUIRED_GATES}
    all_gates_pass = all(status == "PASS" for status in gate_statuses.values())
    if signal["action"] == "APPROVE" and allowed_weight > 0.0 and all_gates_pass:
        return {
            "status": "ACTIVE-RISK BUDGET AVAILABLE — PORTFOLIO RERUN REQUIRED",
            "allowed_weight": allowed_weight,
            "gate_statuses": gate_statuses,
            "message": (
                f"{ticker} has cleared every evidence gate for a separately reviewed satellite sleeve. "
                "Fund it from global equity and rerun every portfolio guardrail before any decision."
            ),
        }
    return {
        "status": f"NO ACTIVE-RISK BUDGET FOR {ticker}",
        "allowed_weight": 0.0,
        "gate_statuses": gate_statuses,
        "message": (
            f"{ticker} has not cleared every evidence gate. Its active-risk budget stays at 0%, "
            "and the diversified global-equity sleeve remains unchanged."
        ),
    }
