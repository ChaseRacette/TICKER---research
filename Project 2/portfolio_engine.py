"""Constrained portfolio engine for Project 2.

The app requests live Yahoo Finance monthly adjusted-close history. Historical averages
are inputs to test, not forecasts or investment advice.
"""
from __future__ import annotations

import csv
import json
from io import StringIO
from math import sqrt
from statistics import fmean, stdev
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SLEEVES = (
    "Treasury reserve",
    "Investment-grade bonds",
    "Global equity index",
    "Private credit proxy",
    "Listed infrastructure",
)
TICKERS = {
    "Treasury reserve": "SGOV",
    "Investment-grade bonds": "LQD",
    "Global equity index": "ACWI",
    "Private credit proxy": "BIZD",
    "Listed infrastructure": "IGF",
}
MIN_WEIGHTS = {
    "Treasury reserve": 0.05,
    "Investment-grade bonds": 0.10,
    "Global equity index": 0.60,
    "Private credit proxy": 0.00,
    "Listed infrastructure": 0.00,
}
MAX_WEIGHTS = {
    "Treasury reserve": 0.15,
    "Investment-grade bonds": 0.25,
    "Global equity index": 0.80,
    "Private credit proxy": 0.10,
    "Listed infrastructure": 0.10,
}
ALTERNATIVES = {"Private credit proxy", "Listed infrastructure"}
LIQUID_SLEEVES = set(SLEEVES) - {"Private credit proxy"}
ALTERNATIVES_CAP = 0.15
LIQUIDITY_FLOOR = 0.90
VOLATILITY_CEILING = 0.15
DRAWDOWN_REVIEW_TRIGGER = 0.25
CPI_ASSUMPTION = 0.025
REAL_RETURN_OBJECTIVE = 0.05
NOMINAL_OBJECTIVE = CPI_ASSUMPTION + REAL_RETURN_OBJECTIVE
STEP = 0.05


class YahooDataError(RuntimeError):
    """Raised when Yahoo Finance cannot supply a usable price history."""


def fetch_yahoo_monthly_prices(years=7, include_metadata=False):
    """Fetch aligned, completed monthly adjusted closes from Yahoo Finance.

    Seven calendar years are requested so the engine can retain the latest sixty
    completed monthly returns (which require sixty-one month-end prices).  No API
    key or third-party package is required.
    """
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=365 * years)
    period1 = int(start.timestamp())
    period2 = int(now.timestamp())
    current_month = now.strftime("%Y-%m")
    series_by_ticker = {}
    price_series_type = {}

    for ticker in TICKERS.values():
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            f"?period1={period1}&period2={period2}&interval=1mo"
            "&events=history&includeAdjustedClose=true"
        )
        request = Request(url, headers={"User-Agent": "Project2PortfolioPilot/1.0 educational-use"})
        try:
            with urlopen(request, timeout=20) as response:
                payload = json.load(response)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
            raise YahooDataError(
                "Yahoo Finance could not be reached. Check your internet connection and try Refresh live data."
            ) from error

        result = (payload.get("chart", {}).get("result") or [None])[0]
        if not result:
            raise YahooDataError(f"Yahoo Finance did not return usable monthly history for {ticker}.")
        adjusted = (result.get("indicators", {}).get("adjclose") or [{}])[0].get("adjclose")
        has_adjusted_close = bool(adjusted and any(value is not None and value > 0 for value in adjusted))
        if has_adjusted_close:
            closes = adjusted
            price_series_type[ticker] = "adjusted close"
        else:
            closes = (result.get("indicators", {}).get("quote") or [{}])[0].get("close")
            price_series_type[ticker] = "unadjusted close fallback"
        timestamps = result.get("timestamp") or []
        points = {}
        for timestamp, close in zip(timestamps, closes or []):
            if close is None or close <= 0:
                continue
            month = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")
            if month != current_month:  # do not treat a partial month as a completed observation
                points[month] = float(close)
        series_by_ticker[ticker] = points

    common_months = sorted(set.intersection(*(set(points) for points in series_by_ticker.values())))
    if len(common_months) < 61:
        raise YahooDataError("Yahoo Finance returned fewer than 61 shared completed month-end prices.")
    dates = common_months[-61:]
    prices = {ticker: [series_by_ticker[ticker][month] for month in dates] for ticker in TICKERS.values()}
    if include_metadata:
        metadata = {
            "provider": "Yahoo Finance chart API",
            "retrieved_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "interval": "1mo",
            "partial_current_month_excluded": True,
            "price_series_type_by_ticker": price_series_type,
        }
        return dates, prices, metadata
    return dates, prices


def portfolio_input_snapshot(dates, prices, estimates, correlations, source_metadata, portfolios):
    """Return a JSON-safe, reproducible record of one live portfolio decision."""
    def serialize_portfolio(portfolio):
        if portfolio is None:
            return None
        return {
            "mandate_verdict": portfolio["verdict"],
            "expected_return": portfolio["expected_return"],
            "volatility": portfolio["volatility"],
            "weights": portfolio["weights"],
            "checks": [
                {"rule": rule, "measured_value": measured, "passed": passed}
                for rule, measured, passed in portfolio["checks"]
            ],
        }

    return {
        "schema_version": 1,
        "snapshot_created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": source_metadata,
        "completed_months": dates,
        "raw_month_end_prices": {
            ticker: {month: price for month, price in zip(dates, values)}
            for ticker, values in prices.items()
        },
        "calculated_inputs": {
            "annualized_historical_estimates": estimates,
            "correlations": correlations,
        },
        "policy_inputs": {
            "cpi_assumption": CPI_ASSUMPTION,
            "real_return_objective": REAL_RETURN_OBJECTIVE,
            "nominal_return_objective": NOMINAL_OBJECTIVE,
            "liquidity_floor": LIQUIDITY_FLOOR,
            "volatility_ceiling": VOLATILITY_CEILING,
        },
        "portfolio_results": {
            name: serialize_portfolio(portfolio)
            for name, portfolio in portfolios.items()
        },
    }


def fetch_yahoo_monthly_price_series(ticker, years=7):
    """Fetch completed month-end prices for one prospective satellite ticker."""
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=365 * years)
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?period1={int(start.timestamp())}&period2={int(now.timestamp())}&interval=1mo"
        "&events=history&includeAdjustedClose=true"
    )
    request = Request(url, headers={"User-Agent": "Project2PortfolioPilot/1.0 educational-use"})
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise YahooDataError(f"Yahoo Finance could not return price history for {ticker}.") from error
    result = (payload.get("chart", {}).get("result") or [None])[0]
    closes = (result or {}).get("indicators", {}).get("adjclose", [{}])[0].get("adjclose")
    closes = closes or ((result or {}).get("indicators", {}).get("quote", [{}])[0].get("close") or [])
    points = {}
    current_month = now.strftime("%Y-%m")
    for timestamp, close in zip((result or {}).get("timestamp") or [], closes):
        if close is not None and float(close) > 0:
            month = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")
            if month != current_month:
                points[month] = float(close)
    return points


def read_prices(csv_source):
    """Read monthly adjusted closes with the five required proxy tickers."""
    if hasattr(csv_source, "read"):
        text = csv_source.read()
        if isinstance(text, bytes):
            text = text.decode("utf-8-sig")
    else:
        with open(csv_source, encoding="utf-8-sig", newline="") as source:
            text = source.read()
    reader = csv.DictReader(StringIO(text))
    required = ["Date", *TICKERS.values()]
    if reader.fieldnames != required:
        raise ValueError("CSV columns must be Date, SGOV, LQD, ACWI, BIZD, and IGF in that order.")
    prices = {ticker: [] for ticker in TICKERS.values()}
    dates = []
    for row_number, row in enumerate(reader, start=2):
        dates.append(row["Date"])
        for ticker in prices:
            try:
                value = float(row[ticker])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Row {row_number} has an invalid {ticker} price.") from error
            if value <= 0:
                raise ValueError(f"Row {row_number} has a non-positive {ticker} price.")
            prices[ticker].append(value)
    if len(dates) < 37:
        raise ValueError("The sensitivity CSV needs at least 37 monthly prices.")
    return dates, prices


def monthly_returns(prices):
    return {
        ticker: [current / previous - 1 for previous, current in zip(values, values[1:])]
        for ticker, values in prices.items()
    }


def correlation(left, right):
    left_mean, right_mean = fmean(left), fmean(right)
    numerator = sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right))
    denominator = (len(left) - 1) * stdev(left) * stdev(right)
    if denominator == 0:
        raise ValueError("Correlation cannot be calculated for a zero-volatility return series.")
    return max(-1.0, min(1.0, numerator / denominator))


def estimate_inputs(csv_source, last_60_months=True):
    """Return annualized historical estimates and correlations mapped to policy sleeves."""
    _, prices = read_prices(csv_source)
    return estimate_inputs_from_prices(prices, last_60_months=last_60_months)


def estimate_inputs_from_prices(prices, last_60_months=True, months=None):
    """Return annualized historical estimates from already-loaded price series.

    ``months`` makes the estimation window explicit for stress testing. The
    historical default remains sixty completed monthly returns.
    """
    returns = monthly_returns(prices)
    if months is None and last_60_months:
        months = 60
    if months is not None:
        if months < 12 or any(len(values) < months for values in returns.values()):
            raise ValueError("The selected estimation window needs at least 12 shared monthly returns.")
        returns = {ticker: values[-months:] for ticker, values in returns.items()}
    estimates = {
        sleeve: {
            "expected_return": fmean(returns[ticker]) * 12,
            "volatility": stdev(returns[ticker]) * sqrt(12),
        }
        for sleeve, ticker in TICKERS.items()
    }
    correlations = {left: {} for left in SLEEVES}
    for left in SLEEVES:
        for right in SLEEVES:
            if left == right:
                correlations[left][right] = 1.0
            elif right in correlations and left in correlations[right]:
                correlations[left][right] = correlations[right][left]
            else:
                correlations[left][right] = correlation(
                    returns[TICKERS[left]], returns[TICKERS[right]]
                )
    return estimates, correlations


def expected_return(weights, estimates):
    return sum(weights[sleeve] * estimates[sleeve]["expected_return"] for sleeve in SLEEVES)


def volatility(weights, estimates, correlations):
    variance = sum(
        weights[left]
        * weights[right]
        * estimates[left]["volatility"]
        * estimates[right]["volatility"]
        * correlations[left][right]
        for left in SLEEVES
        for right in SLEEVES
    )
    return sqrt(max(variance, 0.0))


def constraint_results(weights, estimates, correlations, liquidity_floor=LIQUIDITY_FLOOR, volatility_ceiling=VOLATILITY_CEILING):
    alternatives = sum(weights[sleeve] for sleeve in ALTERNATIVES)
    liquid = sum(weights[sleeve] for sleeve in LIQUID_SLEEVES)
    portfolio_return = expected_return(weights, estimates)
    result = []
    for sleeve in SLEEVES:
        result.append((
            f"{sleeve} range {MIN_WEIGHTS[sleeve]:.0%}–{MAX_WEIGHTS[sleeve]:.0%}",
            weights[sleeve],
            MIN_WEIGHTS[sleeve] <= weights[sleeve] <= MAX_WEIGHTS[sleeve],
        ))
    result.extend([
        (f"CPI + 5% planning objective at least {NOMINAL_OBJECTIVE:.1%}", portfolio_return, portfolio_return >= NOMINAL_OBJECTIVE),
        ("Total alternatives at most 15%", alternatives, alternatives <= ALTERNATIVES_CAP),
        (f"Redeemable within five business days at least {liquidity_floor:.0%}", liquid, liquid >= liquidity_floor),
        (f"Estimated annual volatility at most {volatility_ceiling:.1%}", volatility(weights, estimates, correlations), volatility(weights, estimates, correlations) <= volatility_ceiling),
    ])
    return result


def evaluate(weights, estimates, correlations, liquidity_floor=LIQUIDITY_FLOOR, volatility_ceiling=VOLATILITY_CEILING):
    checks = constraint_results(weights, estimates, correlations, liquidity_floor, volatility_ceiling)
    return {
        "weights": weights,
        "expected_return": expected_return(weights, estimates),
        "volatility": volatility(weights, estimates, correlations),
        "checks": checks,
        "verdict": "pass" if all(passed for _, _, passed in checks) else "fail",
    }


def weight_combinations(index=0, steps_left=20, partial=None):
    """Generate five-percent long-only portfolio weights that add to 100%."""
    partial = {} if partial is None else partial
    if index == len(SLEEVES) - 1:
        yield {**partial, SLEEVES[index]: steps_left * STEP}
        return
    for steps in range(steps_left + 1):
        yield from weight_combinations(index + 1, steps_left - steps, {**partial, SLEEVES[index]: steps * STEP})


def recommended_portfolio(estimates, correlations, liquidity_floor=LIQUIDITY_FLOOR, volatility_ceiling=VOLATILITY_CEILING):
    """Maximize expected return among portfolios meeting policy limits and CPI + 5%."""
    best = None
    for weights in weight_combinations():
        evaluated = evaluate(weights, estimates, correlations, liquidity_floor, volatility_ceiling)
        if evaluated["verdict"] != "pass" or evaluated["expected_return"] < NOMINAL_OBJECTIVE:
            continue
        if best is None or (evaluated["expected_return"], -evaluated["volatility"]) > (
            best["expected_return"], -best["volatility"]
        ):
            best = evaluated
    return best


def equal_weight_baseline(estimates, correlations):
    return evaluate({sleeve: 1 / len(SLEEVES) for sleeve in SLEEVES}, estimates, correlations)


def benchmark_baseline(estimates, correlations):
    return evaluate({
        "Treasury reserve": 0.10,
        "Investment-grade bonds": 0.20,
        "Global equity index": 0.70,
        "Private credit proxy": 0.00,
        "Listed infrastructure": 0.00,
    }, estimates, correlations)


def satellite_portfolio_rerun(base_weights, dates, prices, ticker, ticker_points, satellite_weight=0.05):
    """Test funding a direct-stock satellite from global equity using aligned history.

    This is a historical-input scenario, not a return forecast. It preserves all
    non-equity sleeves and replaces ``satellite_weight`` of global equity with
    the selected U.S. stock.
    """
    if not 0 < satellite_weight <= 0.05:
        raise ValueError("Satellite weight must be greater than 0% and no more than 5%.")
    if any(month not in ticker_points for month in dates):
        raise ValueError(f"{ticker} lacks price observations aligned with the core portfolio window.")
    if base_weights["Global equity index"] < satellite_weight:
        raise ValueError("Global equity allocation is too small to fund the requested satellite.")
    satellite_prices = [ticker_points[month] for month in dates]
    core_returns = monthly_returns(prices)
    satellite_returns = [later / earlier - 1 for earlier, later in zip(satellite_prices, satellite_prices[1:])]
    adjusted_weights = dict(base_weights)
    adjusted_weights["Global equity index"] -= satellite_weight
    returns = []
    for index, satellite_return in enumerate(satellite_returns):
        core_return = sum(
            adjusted_weights[sleeve] * core_returns[TICKERS[sleeve]][index]
            for sleeve in SLEEVES
        )
        returns.append(core_return + satellite_weight * satellite_return)
    nav, peak, max_drawdown = 1.0, 1.0, 0.0
    for monthly_return in returns:
        nav *= 1 + monthly_return
        peak = max(peak, nav)
        max_drawdown = min(max_drawdown, nav / peak - 1)
    expected = fmean(returns) * 12
    risk = stdev(returns) * sqrt(12)
    global_equity_pass = adjusted_weights["Global equity index"] >= MIN_WEIGHTS["Global equity index"]
    return_pass = expected >= NOMINAL_OBJECTIVE
    volatility_pass = risk <= VOLATILITY_CEILING
    return {
        "ticker": ticker,
        "satellite_weight": satellite_weight,
        "base_weights": base_weights,
        "weights": adjusted_weights,
        "expected_return": expected,
        "volatility": risk,
        "max_drawdown": max_drawdown,
        "global_equity_pass": global_equity_pass,
        "return_pass": return_pass,
        "volatility_pass": volatility_pass,
        "passes": global_equity_pass and return_pass and volatility_pass,
    }
