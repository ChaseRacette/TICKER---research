"""Save a reproducible raw-input and decision snapshot from Yahoo Finance data."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from portfolio_engine import (
    benchmark_baseline,
    equal_weight_baseline,
    estimate_inputs_from_prices,
    fetch_yahoo_monthly_prices,
    portfolio_input_snapshot,
    recommended_portfolio,
)


def main():
    parser = argparse.ArgumentParser(description="Save a raw-price and decision-input JSON snapshot.")
    parser.add_argument("--output", required=True, type=Path, help="Destination JSON file; choose a new dated path.")
    args = parser.parse_args()

    dates, prices, source_metadata = fetch_yahoo_monthly_prices(include_metadata=True)
    estimates, correlations = estimate_inputs_from_prices(prices)
    portfolios = {
        "equal_weight": equal_weight_baseline(estimates, correlations),
        "liquid_benchmark": benchmark_baseline(estimates, correlations),
        "racette_recommendation": recommended_portfolio(estimates, correlations),
    }
    snapshot = portfolio_input_snapshot(dates, prices, estimates, correlations, source_metadata, portfolios)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snapshot, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Saved reproducible input snapshot: {args.output}")
    print(f"Completed months: {dates[0]} through {dates[-1]}")


if __name__ == "__main__":
    main()
