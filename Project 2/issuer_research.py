"""Ticker-specific, evidence-gated issuer research for the Racette dashboard.

This module deliberately uses only printed SEC company-fact values and completed
month-end Yahoo Finance prices.  It is a screening control, not an automatic
trading system or an investment recommendation.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import json
from math import sqrt
from statistics import fmean, stdev
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


SEC_HEADERS = {"User-Agent": "Racette Investments educational research contact@example.com"}
YAHOO_HEADERS = {"User-Agent": "RacetteInvestments/1.0 educational-use"}
DISCOUNT_RATE = 0.10
TERMINAL_GROWTH = 0.025
MARGIN_OF_SAFETY = 0.15
MAX_SATELLITE_WEIGHT = 0.05


class IssuerResearchError(RuntimeError):
    """Raised when an issuer cannot be researched from the required public data."""


def _get_json(url: str, headers: dict[str, str]) -> dict:
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=25) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise IssuerResearchError("Public source unavailable. Check your connection and try again.") from error


def _company_for_ticker(ticker: str) -> dict:
    payload = _get_json("https://www.sec.gov/files/company_tickers.json", SEC_HEADERS)
    wanted = ticker.upper().strip()
    for row in payload.values():
        if row.get("ticker", "").upper() == wanted:
            return row
    raise IssuerResearchError(f"{wanted} is not a U.S. SEC reporting-company ticker in the SEC mapping.")


def _annual_values(facts: dict, tags: tuple[str, ...]) -> dict[int, float]:
    """Choose the latest filed annual 10-K fact for each fiscal year."""
    for tag in tags:
        fact = facts.get("us-gaap", {}).get(tag) or facts.get("dei", {}).get(tag)
        if not fact:
            continue
        for unit_rows in fact.get("units", {}).values():
            selected: dict[int, dict] = {}
            for row in unit_rows:
                if row.get("form") != "10-K" or row.get("fp") != "FY" or "fy" not in row or "val" not in row:
                    continue
                # Flows must cover a period; balance-sheet facts can be point-in-time.
                if row.get("start") and row.get("start") == row.get("end"):
                    continue
                prior = selected.get(int(row["fy"]))
                if prior is None or row.get("filed", "") >= prior.get("filed", ""):
                    selected[int(row["fy"])] = row
            if selected:
                return {year: float(row["val"]) for year, row in selected.items()}
    return {}


def _latest_value(facts: dict, tags: tuple[str, ...]) -> float | None:
    for tag in tags:
        fact = facts.get("us-gaap", {}).get(tag) or facts.get("dei", {}).get(tag)
        if not fact:
            continue
        rows = [row for unit_rows in fact.get("units", {}).values() for row in unit_rows if row.get("form") == "10-K" and row.get("val") is not None]
        if rows:
            row = max(rows, key=lambda item: (item.get("end", ""), item.get("filed", "")))
            return float(row["val"])
    return None


def _completed_monthly_prices(ticker: str, years: int = 7) -> dict[str, float]:
    now = datetime.now(timezone.utc)
    start = int((now.timestamp() - years * 365 * 24 * 60 * 60))
    end = int(now.timestamp())
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?period1={start}&period2={end}&interval=1mo&events=history&includeAdjustedClose=true"
    )
    payload = _get_json(url, YAHOO_HEADERS)
    result = (payload.get("chart", {}).get("result") or [None])[0]
    if not result:
        raise IssuerResearchError(f"Yahoo Finance did not return usable price history for {ticker}.")
    closes = (result.get("indicators", {}).get("adjclose") or [{}])[0].get("adjclose")
    closes = closes or (result.get("indicators", {}).get("quote") or [{}])[0].get("close") or []
    current_month = now.strftime("%Y-%m")
    points = {}
    for timestamp, close in zip(result.get("timestamp") or [], closes):
        if close is not None and float(close) > 0:
            month = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")
            if month != current_month:
                points[month] = float(close)
    if len(points) < 61:
        raise IssuerResearchError(f"{ticker} has fewer than 61 completed month-end prices.")
    return points


def _price_stats(ticker: str) -> dict:
    issuer = _completed_monthly_prices(ticker)
    acwi = _completed_monthly_prices("ACWI")
    months = sorted(set(issuer) & set(acwi))[-61:]
    if len(months) < 61:
        raise IssuerResearchError(f"{ticker} does not have 61 month-end prices aligned with ACWI.")
    issuer_values = [issuer[month] for month in months]
    acwi_values = [acwi[month] for month in months]
    issuer_returns = [later / earlier - 1 for earlier, later in zip(issuer_values, issuer_values[1:])]
    acwi_returns = [later / earlier - 1 for earlier, later in zip(acwi_values, acwi_values[1:])]
    mean_issuer, mean_acwi = fmean(issuer_returns), fmean(acwi_returns)
    covariance = sum((x - mean_issuer) * (y - mean_acwi) for x, y in zip(issuer_returns, acwi_returns))
    correlation = covariance / ((len(issuer_returns) - 1) * stdev(issuer_returns) * stdev(acwi_returns))
    peak, drawdown = issuer_values[0], 0.0
    for value in issuer_values:
        peak = max(peak, value)
        drawdown = min(drawdown, value / peak - 1)
    return {
        "latest_price": issuer_values[-1],
        "annualized_volatility": stdev(issuer_returns) * sqrt(12),
        "acwi_correlation": max(-1.0, min(1.0, correlation)),
        "max_drawdown": drawdown,
        "price_month": months[-1],
    }


def _money(value: float | None) -> str:
    return "not known" if value is None else f"${value / 1_000_000:,.0f}m"


def research_ticker(ticker: str) -> dict:
    """Build a dated issuer signal from public 10-K and price evidence."""
    ticker = ticker.upper().strip()
    if not ticker or not ticker.replace("-", "").isalpha() or len(ticker) > 10:
        raise IssuerResearchError("Enter a valid U.S. ticker of up to 10 letters (for example, MSFT).")
    company = _company_for_ticker(ticker)
    cik = f"{int(company['cik_str']):010d}"
    company_facts = _get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", SEC_HEADERS)
    facts = company_facts.get("facts", {})
    # Modern filers normally use the contract-revenue tag; use it before older
    # legacy tags so a stale historical tag cannot hide the current series.
    revenues = _annual_values(facts, ("RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues"))
    net_income = _annual_values(facts, ("NetIncomeLoss",))
    operating_cash_flow = _annual_values(facts, ("NetCashProvidedByUsedInOperatingActivities",))
    capex = _annual_values(facts, ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsForProceedsOfOtherPropertyPlantAndEquipment"))
    shares = _latest_value(facts, ("EntityCommonStockSharesOutstanding", "WeightedAverageNumberOfDilutedSharesOutstanding"))
    cash = _latest_value(facts, ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents")) or 0.0
    debt = sum(value or 0.0 for value in (
        _latest_value(facts, ("LongTermDebtCurrent",)),
        _latest_value(facts, ("LongTermDebtNoncurrent", "LongTermDebt")),
    ))
    price = _price_stats(ticker)
    common_years = sorted(set(operating_cash_flow) & set(capex))[-3:]
    fcf = {year: operating_cash_flow[year] - abs(capex[year]) for year in common_years}
    sufficient_facts = len(revenues) >= 3 and len(net_income) >= 3 and len(fcf) == 3 and shares and shares > 0
    fcf_values = [fcf[year] for year in common_years]
    valid_model = sufficient_facts and min(fcf_values) > 0 and DISCOUNT_RATE > TERMINAL_GROWTH
    intrinsic_value = None
    if valid_model:
        growth = max(-0.10, min(0.10, (fcf_values[-1] / fcf_values[0]) ** (1 / 2) - 1))
        projected = [fcf_values[-1] * (1 + growth) ** year for year in range(1, 6)]
        pv_cash_flows = sum(value / (1 + DISCOUNT_RATE) ** year for year, value in enumerate(projected, start=1))
        terminal_value = projected[-1] * (1 + TERMINAL_GROWTH) / (DISCOUNT_RATE - TERMINAL_GROWTH)
        equity_value = pv_cash_flows + terminal_value / (1 + DISCOUNT_RATE) ** 5 + cash - debt
        intrinsic_value = max(0.0, equity_value / shares)
    sic_description = str(company_facts.get("sicDescription", "")).upper()
    unsupported_model = any(word in sic_description for word in ("BANK", "INSURANCE", "REAL ESTATE INVESTMENT TRUST"))
    gates = {
        "data_integrity": {
            "status": "PASS" if sufficient_facts else "REVIEW",
            "evidence": (
                f"SEC 10-K facts {'include' if sufficient_facts else 'do not yet include'} three annual revenue, income, and free-cash-flow observations plus shares. "
                f"Price history ends {price['price_month']}."
            ),
        },
        "model_validation": {
            "status": "REVIEW" if unsupported_model or not valid_model else "PASS",
            "evidence": (
                "Standard operating-company DCF is not used for the reported industry." if unsupported_model else
                ("Three-year positive free cash flow and a valid discount-rate/terminal-growth relationship support a mechanical DCF check." if valid_model else
                 "The mechanical DCF check is not valid because the required free-cash-flow inputs are missing or not positive.")
            ),
        },
        "valuation_case": {
            "status": "PASS" if intrinsic_value is not None and intrinsic_value >= price['latest_price'] * (1 + MARGIN_OF_SAFETY) else ("FAIL" if intrinsic_value is not None else "REVIEW"),
            "evidence": (
                f"DCF value ${intrinsic_value:,.2f} per share versus latest completed-month price ${price['latest_price']:,.2f}; pass requires a {MARGIN_OF_SAFETY:.0%} margin of safety."
                if intrinsic_value is not None else "No defensible DCF value was calculated, so valuation is not known."
            ),
        },
        "monitoring_conditions": {
            "status": "PASS" if price["max_drawdown"] > -0.50 else "REVIEW",
            "evidence": f"Five-year completed-month maximum drawdown: {price['max_drawdown']:.1%}; review threshold: -50.0%.",
        },
        "portfolio_fit": {
            "status": "PASS" if price["annualized_volatility"] <= 0.50 and price["acwi_correlation"] <= 0.95 else "REVIEW",
            "evidence": f"Five-year annualized volatility: {price['annualized_volatility']:.1%}; correlation to ACWI: {price['acwi_correlation']:.2f}. Limits: 50.0% and 0.95.",
        },
    }
    all_pass = all(gate["status"] == "PASS" for gate in gates.values())
    has_failure = any(gate["status"] == "FAIL" for gate in gates.values())
    # A completed but unfavorable valuation screen is different from incomplete
    # evidence: reject the proposed satellite under this screen, but keep a
    # review state whenever the model cannot honestly reach that conclusion.
    action = "APPROVE" if all_pass else ("REJECT" if has_failure else "WATCH_DEFER")
    return {
        "schema_version": "2.0",
        "issuer": {"ticker": ticker, "legal_name": company_facts.get("entityName", company.get("title", ticker)), "cik": cik},
        "as_of": date.today().isoformat(),
        "action": action,
        "maximum_direct_weight": MAX_SATELLITE_WEIGHT if all_pass else 0.0,
        "funding_source": "Global equity index",
        "source_model_version": "Ticker evidence engine 1.0",
        "evidence_gates": gates,
        "reversal_trigger": "Rerun when a new 10-K is filed, price data changes materially, or a gate stops passing.",
        "decision_note": (
            "All five evidence gates passed; only a separately reviewed 5% satellite test is authorized."
            if all_pass else
            ("At least one completed gate failed. Reject this ticker for the proposed satellite screen and keep diversified global equity unchanged."
             if has_failure else
             "At least one gate needs more evidence. Watch and defer; keep the diversified global-equity sleeve unchanged.")
        ),
        "metrics": {
            "latest_price": price["latest_price"], "price_month": price["price_month"], "intrinsic_value": intrinsic_value,
            "annualized_volatility": price["annualized_volatility"], "acwi_correlation": price["acwi_correlation"],
            "max_drawdown": price["max_drawdown"], "latest_operating_cash_flow": operating_cash_flow.get(max(operating_cash_flow), None) if operating_cash_flow else None,
            "latest_capex": capex.get(max(capex), None) if capex else None,
        },
    }
