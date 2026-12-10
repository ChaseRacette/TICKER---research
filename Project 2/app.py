"""Racette Investments: personal planning and portfolio-policy dashboard."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys

import streamlit as st

PROJECT_DIRECTORY = Path(__file__).parent
sys.path.insert(0, str(PROJECT_DIRECTORY))
from goal_runway import future_value, money, required_monthly_investment  # noqa: E402
from issuer_overlay import issuer_overlay_decision  # noqa: E402
from issuer_research import IssuerResearchError, research_ticker  # noqa: E402
from ai_evidence_brief import AIEvidenceError, committee_readiness, create_evidence_brief  # noqa: E402
from portfolio_engine import (  # noqa: E402
    CPI_ASSUMPTION,
    DRAWDOWN_REVIEW_TRIGGER,
    LIQUIDITY_FLOOR,
    NOMINAL_OBJECTIVE,
    REAL_RETURN_OBJECTIVE,
    SLEEVES,
    TICKERS,
    VOLATILITY_CEILING,
    YahooDataError,
    benchmark_baseline,
    equal_weight_baseline,
    estimate_inputs_from_prices,
    expected_return,
    fetch_yahoo_monthly_price_series,
    fetch_yahoo_monthly_prices,
    monthly_returns,
    portfolio_input_snapshot,
    recommended_portfolio,
    satellite_portfolio_rerun,
)


@st.cache_data(ttl=60 * 60 * 6, show_spinner=False)
def live_market_inputs():
    """Get latest completed monthly Yahoo Finance data and calculate policy inputs."""
    dates, prices, source_metadata = fetch_yahoo_monthly_prices(include_metadata=True)
    estimates, correlations = estimate_inputs_from_prices(prices)
    return dates, prices, estimates, correlations, source_metadata


@st.cache_data(ttl=60 * 60 * 6, show_spinner=False)
def ticker_satellite_rerun(ticker):
    """Rerun the core allocation after funding a 5% ticker sleeve from ACWI."""
    dates, prices, estimates, correlations, _ = live_market_inputs()
    base = recommended_portfolio(estimates, correlations)
    if base is None:
        raise YahooDataError("The current core allocation is not feasible, so a satellite rerun cannot be performed.")
    ticker_points = fetch_yahoo_monthly_price_series(ticker)
    return satellite_portfolio_rerun(base["weights"], dates, prices, ticker, ticker_points)


def verdict_badge(verdict: str) -> str:
    return "PASS" if verdict == "pass" else "FAIL"


def allocation_rail(result):
    """Show portfolio weights as a compact visual rail."""
    if result is None:
        st.warning("No feasible allocation cleared every guardrail.")
        return
    colors = ["#94a3b8", "#5eead4", "#14b8a6", "#0f766e", "#064e3b"]
    segments = "".join(
        f'<div style="width:{result["weights"][sleeve] * 100:.1f}%;background:{color};" '
        f'title="{sleeve}: {result["weights"][sleeve]:.0%}"></div>'
        for sleeve, color in zip(SLEEVES, colors)
        if result["weights"][sleeve] > 0
    )
    st.markdown(f'<div class="allocation-rail">{segments}</div>', unsafe_allow_html=True)
    legend = st.columns(len(SLEEVES))
    for column, sleeve, color in zip(legend, SLEEVES, colors):
        with column:
            st.markdown(f'<span class="legend-dot" style="background:{color}"></span> {sleeve}', unsafe_allow_html=True)
            st.markdown(f'**{result["weights"][sleeve]:.0%}**')


def portfolio_detail(title, result):
    st.markdown(f"### {title}")
    if result is None:
        st.error("No feasible portfolio meets the return objective and every guardrail.")
        return
    expected, risk, verdict = st.columns(3)
    expected.metric("Historical expected return", f"{result['expected_return']:.2%}")
    risk.metric("Estimated volatility", f"{result['volatility']:.2%}")
    verdict.metric("Mandate verdict", verdict_badge(result["verdict"]))
    allocation_rail(result)
    st.markdown("#### Guardrail audit")
    st.dataframe(
        [
            {"Policy rule": label, "Measured": f"{measured:.2%}", "Result": "Pass" if passed else "Fail"}
            for label, measured, passed in result["checks"]
        ],
        column_config={"Policy rule": st.column_config.TextColumn("Policy rule", width="large")},
        hide_index=True,
        width="stretch",
    )


def point_in_time_signal(dates, prices):
    """Return a monitoring-only 10-month ACWI trend reading."""
    closes = prices["ACWI"]
    latest = closes[-1]
    average = sum(closes[-10:]) / 10
    state = "Growth trend intact" if latest >= average else "Caution: trend below average"
    return state, latest, average, dates[-1]


def historical_drawdown_stress(weights, dates, prices):
    """Measure static-target portfolio losses through the available monthly history.

    The calculation rebalances to the supplied target weights each month. It is a
    backward-looking stress observation, not a forecast of the next drawdown.
    """
    returns_by_ticker = monthly_returns(prices)
    monthly_portfolio_returns = [
        sum(weights[sleeve] * returns_by_ticker[TICKERS[sleeve]][index] for sleeve in SLEEVES)
        for index in range(len(dates) - 1)
    ]
    nav = 1.0
    peak = 1.0
    max_drawdown = 0.0
    max_drawdown_date = dates[1]
    for index, monthly_return in enumerate(monthly_portfolio_returns):
        nav *= 1 + monthly_return
        peak = max(peak, nav)
        drawdown = nav / peak - 1
        if drawdown < max_drawdown:
            max_drawdown = drawdown
            max_drawdown_date = dates[index + 1]

    worst_12_month_return = None
    worst_12_month_start = None
    worst_12_month_end = None
    if len(monthly_portfolio_returns) >= 12:
        windows = []
        for start in range(len(monthly_portfolio_returns) - 11):
            cumulative = 1.0
            for monthly_return in monthly_portfolio_returns[start:start + 12]:
                cumulative *= 1 + monthly_return
            windows.append((cumulative - 1, start))
        worst_12_month_return, start = min(windows)
        worst_12_month_start = dates[start + 1]
        worst_12_month_end = dates[start + 12]

    return {
        "max_drawdown": max_drawdown,
        "max_drawdown_date": max_drawdown_date,
        "worst_12_month_return": worst_12_month_return,
        "worst_12_month_start": worst_12_month_start,
        "worst_12_month_end": worst_12_month_end,
    }


def parse_currency(text: str, label: str, minimum: float = 0.0) -> float:
    """Accept dollar signs and commas from a personal-planning input field."""
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        amount = float(cleaned)
    except ValueError as error:
        raise ValueError(f"Enter a valid dollar amount for {label}.") from error
    if amount < minimum:
        raise ValueError(f"{label} must be at least {money(minimum)}.")
    return amount


def apply_style():
    st.markdown(
        """<style>
        :root { color-scheme: light; }
        html, body, [data-testid="stAppViewContainer"], .stApp { background: #f8fafc !important; color: #0f172a !important; }
        .block-container { max-width: 1240px; padding-top: 2.5rem; }
        .hero { background: #0f172a; color: #f8fafc; border-radius: 22px; padding: 1.7rem 1.9rem; margin-bottom: 1rem; }
        .hero h1 { margin: 0 0 .35rem; font-size: 2.45rem; }
        .hero p { margin: 0; color: #cbd5e1; font-size: 1.03rem; }
        .eyebrow { color: #5eead4; font-size: .8rem; font-weight: 750; letter-spacing: .11em; text-transform: uppercase; }
        .section-label { color: #0f766e; font-size: .8rem; letter-spacing: .11em; font-weight: 750; margin-top: 1.35rem; }
        [data-testid="stMetric"] { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 14px; padding: .8rem; }
        [data-testid="stMetric"] * { color: #0f172a !important; }
        [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p { color: #334155 !important; font-weight: 650; }
        [data-testid="stForm"] { background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 16px; padding: 1.1rem; }
        [data-baseweb="input"] > div, [data-baseweb="select"] > div { background: #ffffff !important; border-color: #94a3b8 !important; }
        [data-baseweb="input"] input, [data-baseweb="select"] input, [data-baseweb="select"] div { color: #0f172a !important; -webkit-text-fill-color: #0f172a !important; }
        [data-baseweb="select"] svg { fill: #0f766e !important; }
        [data-testid="stSlider"] [data-baseweb="slider"] > div > div { background-color: #0f766e; }
        div[data-testid="stFormSubmitButton"] > button {
            background: #0f766e !important; border-color: #0f766e !important;
            color: #ffffff !important; font-weight: 750 !important;
        }
        div[data-testid="stFormSubmitButton"] > button * { color: #ffffff !important; }
        .allocation-rail { display:flex; height:30px; overflow:hidden; border-radius:10px; background:#cbd5e1; margin:1.05rem 0 .65rem; }
        .legend-dot { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:5px; }
        .outcome { background:#ecfdf5; border-left:5px solid #059669; border-radius:10px; padding:1rem 1.1rem; color:#064e3b; }
        .pilot-note { background:#fffbeb; border-left:4px solid #d97706; border-radius:8px; padding:.9rem 1rem; color:#78350f; }
        div[data-testid="stTabs"] button [data-testid="stMarkdownContainer"] p { color:#0f766e; font-weight:700; }
        [data-testid="stDeployButton"], .stDeployButton, button[title="Deploy"], button[aria-label="Deploy"],
        [data-testid="stHeaderActionElements"] { display: none !important; }
        @media (prefers-color-scheme: dark) {
            .stApp { color: #ffffff !important; }
        }
        </style>""",
        unsafe_allow_html=True,
    )


def intake_screen():
    """Collect committee scenario inputs before showing the dashboard."""
    st.markdown(
        """<div class="hero"><div class="eyebrow">Meridian Foundation Reserve Committee workspace</div>
        <h1>Racette Investments</h1>
        <p>Enter the committee scenario, then review the portfolio, guardrails, and stress tests.</p></div>""",
        unsafe_allow_html=True,
    )
    st.caption("Educational committee-planning tool only; inputs stay in this browser session and are not saved by the app. Not investment, tax, or financial advice.")
    st.markdown('<div class="section-label">Enter the committee scenario</div>', unsafe_allow_html=True)
    with st.form("personal_plan_input"):
        first, second, third = st.columns(3)
        with first:
            st.text_input("Investable balance", value="$25,000,000", key="plan_savings")
        with second:
            st.text_input("Cash Emergency Fund", value="$3,000,000", key="plan_reserve")
            st.caption("Recommended: 6 months of living expenses")
            st.text_input("Planned monthly investment", value="$0", key="plan_monthly")
        with third:
            st.text_input("Desired final portfolio value", value="$74,000,000", key="plan_goal")
            st.slider("Years to goal", min_value=1, max_value=40, value=15, key="plan_years")
            st.selectbox("Risk preference", ("Medium-high growth", "Moderate growth", "Conservative"), key="plan_risk")
        submitted = st.form_submit_button("Run committee scenario", type="primary", use_container_width=True)
    if submitted:
        try:
            st.session_state.submitted_plan = {
                "savings": parse_currency(st.session_state.plan_savings, "investable balance"),
                "reserve": parse_currency(st.session_state.plan_reserve, "cash emergency fund"),
                "monthly": parse_currency(st.session_state.plan_monthly, "planned monthly investment"),
                "goal": parse_currency(st.session_state.plan_goal, "desired final portfolio value"),
                "years": st.session_state.plan_years,
                "risk": st.session_state.plan_risk,
            }
        except ValueError as error:
            st.error(str(error))
            return
        st.session_state.plan_ready = True
        st.rerun()


def plan_values():
    """Read the submitted personal-plan values from the Streamlit session."""
    return st.session_state["submitted_plan"]


def personal_plan_tab(values):
    """Render the personal-planning view using the submitted inputs."""
    years = values["years"]
    projected = future_value(values["savings"], values["monthly"], NOMINAL_OBJECTIVE, years)
    required = required_monthly_investment(values["savings"], values["goal"], NOMINAL_OBJECTIVE, years)
    gap = projected - values["goal"]

    st.markdown('<div class="section-label">Your runway</div>', unsafe_allow_html=True)
    first, second, third, fourth = st.columns(4)
    first.metric(f"Projected value in {years} years", money(projected))
    second.metric("Desired final value", money(values["goal"]))
    third.metric("Ahead / behind goal", money(gap), delta_color="normal" if gap >= 0 else "inverse")
    fourth.metric("Cash Emergency Fund", money(values["reserve"]))
    if gap >= 0:
        st.markdown(f'<div class="outcome"><b>On pace.</b> At the {NOMINAL_OBJECTIVE:.1%} planning objective, your current plan projects {money(gap)} above the selected goal. This is a planning estimate, not a forecast.</div>', unsafe_allow_html=True)
    else:
        additional = max(0.0, required - values["monthly"])
        st.markdown(f'<div class="outcome"><b>Not on pace yet.</b> Reaching the goal at the {NOMINAL_OBJECTIVE:.1%} planning objective would require about {money(required)} per month—{money(additional)} more than the current monthly plan.</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-label">Your path</div>', unsafe_allow_html=True)
    milestones = [
        {"Year": year, "Projected portfolio value": future_value(values["savings"], values["monthly"], NOMINAL_OBJECTIVE, year)}
        for year in range(years + 1)
    ]
    chart_encoding = {
        "x": {
            "field": "Year",
            "type": "quantitative",
            "title": "Year",
            "axis": {"format": "d"},
        },
        "y": {
            "field": "Projected portfolio value",
            "type": "quantitative",
            "title": "Projected portfolio value",
            "axis": {"format": "$,.0f"},
        },
    }
    tooltip = [
        {"field": "Year", "type": "quantitative", "format": ".0f"},
        {
            "field": "Projected portfolio value",
            "type": "quantitative",
            "format": "$,.0f",
        },
    ]
    runway_chart = {
        "layer": [
            {
                "mark": {"type": "line", "color": "#0f766e", "strokeWidth": 3},
                "encoding": chart_encoding,
            },
            {
                "mark": {"type": "point", "opacity": 0, "size": 180},
                "params": [
                    {
                        "name": "hovered_year",
                        "select": {
                            "type": "point",
                            "fields": ["Year"],
                            "nearest": True,
                            "on": "pointerover",
                            "clear": "pointerout",
                        },
                    }
                ],
                "encoding": {**chart_encoding, "tooltip": tooltip},
            },
            {
                "transform": [{"filter": {"param": "hovered_year"}}],
                "mark": {
                    "type": "point",
                    "filled": True,
                    "color": "#0f766e",
                    "size": 115,
                    "stroke": "#ffffff",
                    "strokeWidth": 2,
                },
                "encoding": chart_encoding,
            },
        ],
        "height": 290,
    }
    st.vega_lite_chart(milestones, runway_chart, width="stretch")

    horizon_fit = years >= 10
    risk_fit = values["risk"] == "Medium-high growth"
    st.markdown('<div class="section-label">Fit with the Racette policy</div>', unsafe_allow_html=True)
    fit = st.columns(3)
    fit[0].metric("Long-horizon fit", "PASS" if horizon_fit else "REVIEW", f"Input: {years} years")
    fit[1].metric("Medium-high growth preference", "PASS" if risk_fit else "REVIEW", values["risk"])
    fit[2].metric("Cash held outside projection", money(values["reserve"]), "Not invested in the return estimate")
    if not (horizon_fit and risk_fit):
        st.warning("Your inputs do not fully fit the current medium-high-growth policy. Review the goal horizon or risk preference instead of forcing this allocation onto your situation.")


def portfolio_tab():
    """Render the live-data portfolio comparison and policy checks."""
    st.markdown('<div class="section-label">Live market feed</div>', unsafe_allow_html=True)
    left, right = st.columns([4, 1])
    with left:
        st.markdown("**Live source:** Yahoo Finance monthly adjusted-close history · refreshes at most every six hours")
    with right:
        if st.button("Refresh live data", use_container_width=True):
            live_market_inputs.clear()
            st.rerun()
    try:
        dates, prices, estimates, correlations, source_metadata = live_market_inputs()
    except YahooDataError as error:
        st.error(str(error))
        st.info("Reconnect to the internet and use **Refresh live data** to run this view.")
        return

    data_date, window, decision = st.columns(3)
    data_date.metric("Latest completed month", dates[-1])
    window.metric("Estimation window", f"{dates[0]} to {dates[-1]}")
    decision.metric("Committee posture", "PILOT")
    st.dataframe(
        [
            {"Sleeve": sleeve, "Ticker": TICKERS[sleeve], "Historical annual return": f"{estimates[sleeve]['expected_return']:.2%}", "Historical annual volatility": f"{estimates[sleeve]['volatility']:.2%}"}
            for sleeve in SLEEVES
        ],
        column_config={"Sleeve": st.column_config.TextColumn("Sleeve", width="large")},
        hide_index=True,
        width="stretch",
    )
    with st.expander("Data card · what the live feed means"):
        st.markdown("Yahoo Finance supplies monthly adjusted closing prices for SGOV, LQD, ACWI, BIZD, and IGF. The app excludes the partial current month, then uses the most recent 60 completed monthly returns. Returns, volatility, and correlations are calculated locally from those prices. Historical averages are inputs, not forecasts.")
        series_types = source_metadata["price_series_type_by_ticker"]
        st.caption("Price-series type: " + " · ".join(f"{ticker}: {series_types[ticker]}" for ticker in TICKERS.values()))

    st.markdown('<div class="section-label">Strategy guardrails</div>', unsafe_allow_html=True)
    objective, volatility, liquidity, horizon = st.columns(4)
    objective.metric("Return objective", f"CPI + {REAL_RETURN_OBJECTIVE:.0%}", f"{NOMINAL_OBJECTIVE:.1%} nominal at {CPI_ASSUMPTION:.1%} CPI")
    volatility.metric("Volatility ceiling", f"{VOLATILITY_CEILING:.0%}")
    liquidity.metric("Liquidity floor", f"{LIQUIDITY_FLOOR:.0%}")
    horizon.metric("Investment horizon", "15 years")
    st.caption("At least 90% must be redeemable within five business days. Alternatives are capped at 15%; private credit is capped at 10%. Annual review only; rebalance after a sleeve drifts more than five percentage points.")

    st.markdown('<div class="section-label">Compare the routes</div>', unsafe_allow_html=True)
    equal = equal_weight_baseline(estimates, correlations)
    benchmark = benchmark_baseline(estimates, correlations)
    recommended = recommended_portfolio(estimates, correlations)
    snapshot = portfolio_input_snapshot(
        dates,
        prices,
        estimates,
        correlations,
        source_metadata,
        {
            "equal_weight": equal,
            "liquid_benchmark": benchmark,
            "racette_recommendation": recommended,
        },
    )
    st.download_button(
        "Download reproducible decision inputs (.json)",
        data=json.dumps(snapshot, indent=2, sort_keys=True),
        file_name=f"racette-input-snapshot-{dates[-1]}.json",
        mime="application/json",
        help="Save this file with your decision record. It preserves the raw completed month-end prices, series type, calculated inputs, and portfolio result used on this screen.",
    )
    for column, title, description, portfolio in zip(
        st.columns(3),
        ("Equal start", "Liquid benchmark", "Racette route"),
        ("20% in every sleeve", "70% global equity · 20% bonds · 10% Treasuries", "Maximum historical return after every guardrail"),
        (equal, benchmark, recommended),
    ):
        with column:
            st.markdown(f"**{title}**")
            st.caption(description)
            st.metric("Mandate status", "NO FEASIBLE MIX" if portfolio is None else verdict_badge(portfolio["verdict"]))
            if portfolio is not None:
                st.caption(f"Return {portfolio['expected_return']:.2%} · Volatility {portfolio['volatility']:.2%}")

    equal_tab, benchmark_tab, recommended_tab = st.tabs(["Equal start", "Liquid benchmark", "Racette route"])
    with equal_tab:
        portfolio_detail("Equal-weight baseline", equal)
    with benchmark_tab:
        portfolio_detail("70 / 20 / 10 benchmark", benchmark)
    with recommended_tab:
        portfolio_detail("Constrained pilot allocation", recommended)
        st.markdown('<div class="pilot-note"><b>Pilot decision:</b> test this process before adopting it. It is selected from live historical inputs, but remains subject to the monitoring triggers below.</div>', unsafe_allow_html=True)


def monitoring_tab():
    """Render the monitoring signal, stress test, and stopping condition."""
    try:
        dates, prices, estimates, correlations, _ = live_market_inputs()
    except YahooDataError as error:
        st.error(str(error))
        return
    base_recommendation = recommended_portfolio(estimates, correlations)
    if base_recommendation is None:
        st.error("No base portfolio is available for the historical drawdown stress test.")
        return

    st.markdown('<div class="section-label">Historical drawdown stress</div>', unsafe_allow_html=True)
    drawdown_stress = historical_drawdown_stress(base_recommendation["weights"], dates, prices)
    drawdown_columns = st.columns(3)
    drawdown_columns[0].metric("Maximum historical drawdown", f"{drawdown_stress['max_drawdown']:.2%}")
    drawdown_columns[1].metric(
        "Worst rolling 12-month return",
        f"{drawdown_stress['worst_12_month_return']:.2%}",
        f"{drawdown_stress['worst_12_month_start']} to {drawdown_stress['worst_12_month_end']}",
    )
    trigger_hit = abs(drawdown_stress["max_drawdown"]) >= DRAWDOWN_REVIEW_TRIGGER
    drawdown_columns[2].metric(
        f"{DRAWDOWN_REVIEW_TRIGGER:.0%} review trigger",
        "HIT" if trigger_hit else "NOT HIT",
        f"Worst point: {drawdown_stress['max_drawdown_date']}",
    )
    if trigger_hit:
        st.error("PAUSE AND REVIEW: the historical drawdown crossed the policy trigger.")
    else:
        st.success("The observed historical drawdown stayed inside the 25% pause-and-review trigger. This is history, not a guarantee about future losses.")
    with st.expander("How the historical drawdown stress works"):
        st.markdown(
            "The app applies the recommended target weights to the actual monthly Yahoo Finance returns, rebalanced monthly, across the available five-year window. "
            "It records the largest peak-to-trough portfolio decline and the worst rolling 12-month return. This is more realistic than changing one assumption because it uses the assets' actual co-movements during the observed period; it still does not forecast the next crisis."
        )

    st.markdown('<div class="section-label">Assumption, window, cost, and constraint stress</div>', unsafe_allow_html=True)
    signal, close, moving_average, signal_date = point_in_time_signal(dates, prices)
    signal_column, stress_column = st.columns(2)
    with signal_column:
        st.metric("ACWI 10-month trend", signal)
        st.caption(f"As of {signal_date}: ACWI adjusted close {close:.2f} versus its trailing 10-month average of {moving_average:.2f}.")
        with st.expander("Signal data card"):
            st.markdown("**Purpose:** monitoring only, not an automatic trading rule.  \n**Availability:** calculated from completed ACWI month-end closes available on or before the displayed month.  \n**Limitation:** it can lag reversals and does not predict returns.")
    with stress_column:
        st.markdown("#### Changed-input stress test")
        bond_return_percent = st.slider("Assumed annual return for investment-grade bonds (%)", min_value=-2.0, max_value=8.0, value=4.0, step=0.5, format="%.1f%%")
        stressed_estimates = deepcopy(estimates)
        original = stressed_estimates["Investment-grade bonds"]["expected_return"]
        stressed_estimates["Investment-grade bonds"]["expected_return"] = bond_return_percent / 100
        stressed = recommended_portfolio(stressed_estimates, correlations)
        st.caption(f"Changes LQD's historical input from {original:.2%} to {bond_return_percent:.1f}%; all other live inputs remain unchanged.")
        if stressed is None:
            st.error("STOP: no portfolio meets the objective and every guardrail under this input.")
        else:
            st.metric("Stress-test result", "STILL FEASIBLE")
            st.caption(f"Return {stressed['expected_return']:.2%} · Volatility {stressed['volatility']:.2%}")
    st.markdown('<div class="section-label">Decision-critical global-equity return stress</div>', unsafe_allow_html=True)
    base_equity_return = estimates["Global equity index"]["expected_return"]
    global_equity_weight = base_recommendation["weights"]["Global equity index"]
    other_sleeves_return = sum(
        base_recommendation["weights"][sleeve] * estimates[sleeve]["expected_return"]
        for sleeve in SLEEVES
        if sleeve != "Global equity index"
    )
    break_even_equity_return = (NOMINAL_OBJECTIVE - other_sleeves_return) / global_equity_weight
    slider_default = round(base_equity_return * 100 * 2) / 2
    slider_maximum = max(20.0, slider_default + 5.0)
    equity_stress_column, buffer_column, action_column = st.columns(3)
    with equity_stress_column:
        stressed_equity_return_percent = st.slider(
            "Assumed annual return for global equity (%)",
            min_value=-5.0,
            max_value=slider_maximum,
            value=slider_default,
            step=0.5,
            format="%.1f%%",
            key="global_equity_return_stress",
        )
        st.caption(f"Base five-year historical input: {base_equity_return:.2%}. This holds the current allocation fixed before considering any new allocation.")
    stressed_equity_estimates = deepcopy(estimates)
    stressed_equity_estimates["Global equity index"]["expected_return"] = stressed_equity_return_percent / 100
    held_allocation_return = expected_return(base_recommendation["weights"], stressed_equity_estimates)
    return_buffer = held_allocation_return - NOMINAL_OBJECTIVE
    stressed_recommendation = recommended_portfolio(stressed_equity_estimates, correlations)
    with buffer_column:
        st.metric("Break-even global-equity return", f"{break_even_equity_return:.2%}")
        st.caption(f"The current allocation needs at least this global-equity assumption to meet its {NOMINAL_OBJECTIVE:.1%} planning objective.")
    with action_column:
        st.metric("Current allocation under stress", f"{held_allocation_return:.2%}")
        if return_buffer >= 0:
            st.success(f"PASS: {return_buffer:.2%} above the planning objective. The individual-stock pilot may proceed to its separate checks.")
        else:
            st.error(f"PAUSE: {abs(return_buffer):.2%} below the planning objective. Defer any individual-stock pilot and review the core portfolio first.")
    if stressed_recommendation is None:
        st.warning("No alternative core allocation clears every rule at this global-equity assumption. Do not allocate until the committee revisits the mandate or assumptions.")
    else:
        st.caption(
            f"If the committee re-optimizes after this stress, the best feasible core allocation uses "
            f"{stressed_recommendation['weights']['Global equity index']:.0%} global equity and targets "
            f"{stressed_recommendation['expected_return']:.2%}. This is a review option, not an automatic trade."
        )

    window_column, cost_column, constraint_column = st.columns(3)
    with window_column:
        st.markdown("#### Estimation-window stress")
        window_months = st.select_slider("Completed monthly returns", options=[36, 48, 60], value=36)
        window_estimates, window_correlations = estimate_inputs_from_prices(prices, months=window_months)
        window_recommendation = recommended_portfolio(window_estimates, window_correlations)
        if window_recommendation is None:
            st.error("STOP: no feasible portfolio using this history window.")
        else:
            st.metric("Window result", "STILL FEASIBLE")
            st.caption(f"Return {window_recommendation['expected_return']:.2%} · Volatility {window_recommendation['volatility']:.2%}")
    with cost_column:
        st.markdown("#### Implementation-cost stress")
        annual_cost_percent = st.slider("Annual all-in implementation cost (%)", min_value=0.0, max_value=2.0, value=0.25, step=0.05, format="%.2f%%")
        net_return = base_recommendation["expected_return"] - annual_cost_percent / 100
        cost_passes = net_return >= NOMINAL_OBJECTIVE
        st.metric("Net return after cost", f"{net_return:.2%}")
        if cost_passes:
            st.caption(f"PASS: still above the {NOMINAL_OBJECTIVE:.1%} planning objective after cost.")
        else:
            st.error(f"STOP: net return falls below the {NOMINAL_OBJECTIVE:.1%} planning objective.")
    with constraint_column:
        st.markdown("#### Tighter-constraint stress")
        stress_volatility = st.slider("Tighter volatility ceiling (%)", min_value=10.0, max_value=15.0, value=12.5, step=0.5, format="%.1f%%")
        stress_liquidity = st.slider("Tighter liquidity floor (%)", min_value=90.0, max_value=100.0, value=95.0, step=5.0, format="%.0f%%")
        constrained = recommended_portfolio(
            estimates,
            correlations,
            liquidity_floor=stress_liquidity / 100,
            volatility_ceiling=stress_volatility / 100,
        )
        if constrained is None:
            st.error("STOP: no feasible portfolio under the tighter rules.")
        else:
            st.metric("Constraint result", "STILL FEASIBLE")
            st.caption(f"Return {constrained['expected_return']:.2%} · Volatility {constrained['volatility']:.2%}")
    st.warning(f"**Pause and review:** stop new allocations if no feasible portfolio clears the CPI + 5% objective and every guardrail. Also pause and review liquidity, assumptions, and mandate compliance after a {DRAWDOWN_REVIEW_TRIGGER:.0%} drawdown; do not automatically sell.")


def render_current_control(slot, signal, issuer, rerun, brief, readiness):
    """Fill the control summary in its reserved position below the evidence gates."""
    with slot.container():
        st.markdown("#### Evidence Gate Analysis")
        if brief is None:
            st.info(
                "**NOT CLEARED — Run the Risk Assessment.** The initial code-based screen is available, "
                "but the app will show its final evidence-gate result and explanation only after a cited Purdue GenAI Risk Assessment is generated."
            )
            return
        if readiness["status"] == "APPROVE":
            st.success(
                f"**PASS — {issuer['ticker']} cleared the evidence-gate analysis.** All five evidence gates passed, "
                "the 5% portfolio rerun passed its policy checks, and the cited AI portfolio-fit review concluded that it fits the stated policy. "
                f"The maximum direct sleeve remains {readiness['allowed_weight']:.0%}, funded from **{signal['funding_source']}**."
            )
            return
        blockers = []
        gate_labels = {
            "data_integrity": "Data integrity", "model_validation": "Model validation",
            "valuation_case": "Valuation case", "monitoring_conditions": "Monitoring conditions",
            "portfolio_fit": "Portfolio fit",
        }
        for name, gate in signal["evidence_gates"].items():
            if gate["status"] != "PASS":
                blockers.append(f"**{gate_labels[name]} — {gate['status']}.** {gate['evidence']}")
        if rerun is None:
            blockers.append("**5% satellite portfolio rerun — NOT KNOWN.** The app could not calculate the full-portfolio effect from the available price history.")
        elif not rerun["global_equity_pass"]:
            blockers.append("**Global-equity funding rule — FAIL.** Funding the satellite would move global equity below its 60% policy minimum.")
        elif not rerun["return_pass"]:
            blockers.append(f"**CPI + 5% return objective — FAIL.** The 5% satellite rerun produced {rerun['expected_return']:.2%}, below the {NOMINAL_OBJECTIVE:.1%} objective.")
        elif not rerun["volatility_pass"]:
            blockers.append(f"**15% total-portfolio volatility ceiling — FAIL.** The 5% satellite rerun produced {rerun['volatility']:.2%} volatility.")
        if signal["action"] == "APPROVE":
            if brief is None:
                blockers.append("**Cited AI portfolio-fit review — PENDING.** Generate and review a valid filing brief before the screen can be committee-ready.")
            elif brief["portfolio_fit_assessment"] != "fits_policy":
                blockers.append(f"**Cited AI portfolio-fit review — {brief['portfolio_fit_assessment'].upper()}.** {brief['portfolio_fit_explanation']}")
        st.error(f"**NOT CLEARED — {issuer['ticker']} remains {readiness['status']}.** {readiness['reason']}")
        if blockers:
            st.markdown("**Controls requiring attention:**")
            for blocker in blockers:
                st.markdown(f"- {blocker}")


def issuer_overlay_tab(values):
    """Research a user-entered ticker and turn evidence into a portfolio control."""
    st.markdown('<div class="section-label">Evidence gated satellite allocation</div>', unsafe_allow_html=True)
    st.caption("Enter a U.S. SEC-reporting company. The screen uses its public 10-K facts and completed month-end prices; it never automatically trades or changes the Racette core allocation.")
    if "issuer_ticker_input" not in st.session_state:
        st.session_state.issuer_ticker_input = "MSFT"
    with st.form("issuer_research_form"):
        # The explicit key prevents Streamlit from reusing a stale MSFT widget
        # value after a new company has been researched.
        ticker = st.text_input("U.S. ticker", max_chars=10, key="issuer_ticker_input").upper().strip()
        submitted = st.form_submit_button("Research ticker", type="primary")
    if submitted:
        try:
            with st.spinner(f"Collecting public filing and price evidence for {ticker}..."):
                st.session_state["issuer_signal"] = research_ticker(ticker)
                st.session_state["issuer_researched_ticker"] = ticker
                st.session_state.pop("ai_evidence_brief", None)
        except IssuerResearchError as error:
            st.error(str(error))
            return
    signal = st.session_state.get("issuer_signal")
    if signal is None:
        st.info("Enter a ticker and select Research ticker to create a company-specific evidence record.")
        return
    decision = issuer_overlay_decision(signal)
    issuer = signal["issuer"]
    try:
        rerun = ticker_satellite_rerun(issuer["ticker"])
    except (YahooDataError, ValueError) as error:
        rerun = None
        st.warning(f"The 5% satellite portfolio rerun is not available: {error}")
    identity, status, allowance, source = st.columns(4)
    identity.metric("Issuer", issuer["ticker"], issuer["legal_name"])
    status.metric("Research action", signal["action"])
    allowance.metric(f"{issuer['ticker']} active-risk budget", f"{decision['allowed_weight']:.0%}")
    source.metric("Research as-of date", signal["as_of"])
    if decision["allowed_weight"] == 0.0:
        st.info(decision["message"])
    else:
        st.warning(decision["message"])
    gate_labels = {
        "data_integrity": "Data integrity",
        "model_validation": "Model validation",
        "valuation_case": "Valuation case",
        "monitoring_conditions": "Monitoring conditions",
        "portfolio_fit": "Portfolio fit",
    }
    st.markdown("#### The five evidence gates")
    st.dataframe(
        [
            {
                "Gate": gate_labels[name],
                "Status": gate["status"],
                "Current evidence": gate["evidence"],
            }
            for name, gate in signal["evidence_gates"].items()
        ],
        column_config={"Gate": st.column_config.TextColumn("Gate", width="medium"), "Current evidence": st.column_config.TextColumn("Current evidence", width="large")},
        hide_index=True,
        width="stretch",
    )
    current_control_slot = st.empty()
    metrics = signal.get("metrics", {})
    st.markdown("#### What the screen calculated")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Latest completed-month price", f"${metrics.get('latest_price', 0):,.2f}", metrics.get("price_month", "not known"))
    intrinsic = metrics.get("intrinsic_value")
    metric_columns[1].metric("Mechanical DCF value", "Not known" if intrinsic is None else f"${intrinsic:,.2f}", "10.0% discount rate · 2.5% terminal growth")
    metric_columns[2].metric("Five-year volatility", f"{metrics.get('annualized_volatility', 0):.1%}")
    metric_columns[3].metric("ACWI correlation", f"{metrics.get('acwi_correlation', 0):.2f}")
    brief = st.session_state.get("ai_evidence_brief")
    if brief and brief.get("brief_schema") != 5:
        st.session_state.pop("ai_evidence_brief", None)
        brief = None
        st.info("The prior AI brief used an earlier, less specific format. It has been cleared. Generate a new Risk Assessment using the stronger evidence guard.")
    st.markdown("#### Risk Assessment")
    st.caption("This Risk Assessment uses Purdue GenAI to explain two to four key cited risks from the retrieved public 10-K excerpt. It is not a claim to cover every risk in the full filing. It cannot change the DCF, gates, action, or allowed weight.")
    try:
        genai_key = str(st.secrets.get("GENAI_API_KEY", "")).strip()
        genai_model = str(st.secrets.get("GENAI_MODEL", "gpt-oss:120b")).strip()
    except (FileNotFoundError, AttributeError):
        genai_key, genai_model = "", "gpt-oss:120b"
    if not genai_key:
        st.warning("Purdue GenAI Studio is not configured. Add GENAI_API_KEY to your local .streamlit/secrets.toml file; never commit that file.")
    else:
        consent = st.checkbox(
            "I understand this sends public 10-K excerpts and code-calculated screen/rerun results to Purdue GenAI Studio.",
            key="genai_public_filing_consent",
        )
        if st.button("Generate guarded filing brief", disabled=not consent, use_container_width=True):
            try:
                # Never leave an outdated brief on screen if a fresh request fails.
                st.session_state.pop("ai_evidence_brief", None)
                brief = None
                with st.spinner("Reading public 10-K evidence with Purdue GenAI Studio..."):
                    investor_context = {
                        "risk_preference": values["risk"],
                        "investment_horizon_years": values["years"],
                        "core_policy": "Diversified global equity remains the core; any single-stock satellite is capped at 5% and funded from global equity.",
                        "portfolio_risk_limits": "Estimated total-portfolio volatility ceiling is 15%; pause and review after a 25% drawdown.",
                        "five_percent_satellite_rerun": rerun,
                    }
                    st.session_state["ai_evidence_brief"] = create_evidence_brief(signal, genai_key, genai_model, investor_context)
            except AIEvidenceError as error:
                st.error(str(error))
    brief = st.session_state.get("ai_evidence_brief")
    if brief:
        st.markdown("#### Ticker-specific AI assessment")
        st.markdown(brief["ticker_specific_assessment"])
        st.info(f"**AI risk summary:** {brief['risk_summary']}")
        left, right = st.columns(2)
        left.metric("AI confidence", brief["confidence"].upper())
        right.metric("Permitted implication", brief["portfolio_implication"].upper())
        st.markdown(f"**AI portfolio-fit assessment:** `{brief['portfolio_fit_assessment']}`  \n{brief['portfolio_fit_explanation']}")
        for item in brief["evidence"]:
            st.markdown(f"**Claim:** {item['claim']}\n\n> {item['quote']}")
        st.caption(f"Source: latest 10-K filed {brief['filing_date']}. Verify every quote before relying on this explanation.")
        st.link_button("Open cited SEC filing", brief["filing_url"])
    st.markdown("#### How the portfolio rules apply")
    rule_left, rule_right = st.columns(2)
    rule_left.info("**5% satellite cap — enforced.** The application caps any direct-stock research allowance at 5%. This is a portfolio rule; it does not need to appear in the company’s 10-K.")
    if rerun is None:
        rule_right.warning("**15% total-portfolio volatility ceiling — not known.** The portfolio rerun was unavailable, so the app cannot test this limit yet.")
    else:
        rule_right.success(f"**15% total-portfolio volatility ceiling — tested.** With a 5% {issuer['ticker']} sleeve funded from global equity, simulated portfolio volatility is {rerun['volatility']:.1%}.")
        st.markdown("#### What happens if we add it?")
        rerun_metrics = st.columns(4)
        rerun_metrics[0].metric("Satellite allocation", f"{rerun['satellite_weight']:.0%}", "Funded from global equity")
        rerun_metrics[1].metric("Historical-input return", f"{rerun['expected_return']:.2%}", "Needs CPI + 5%")
        rerun_metrics[2].metric("Simulated total volatility", f"{rerun['volatility']:.2%}", "Limit: 15.00%")
        rerun_metrics[3].metric("Historical max drawdown", f"{rerun['max_drawdown']:.2%}")
        st.dataframe(
            [
                {"Policy check": "Global equity remains at least 60%", "Result": "PASS" if rerun["global_equity_pass"] else "FAIL"},
                {"Policy check": "Historical-input return reaches CPI + 5%", "Result": "PASS" if rerun["return_pass"] else "FAIL"},
                {"Policy check": "Simulated total volatility at most 15%", "Result": "PASS" if rerun["volatility_pass"] else "FAIL"},
            ],
            hide_index=True,
            width="stretch",
        )
    readiness = committee_readiness(signal, brief, rerun)
    render_current_control(current_control_slot, signal, issuer, rerun, brief, readiness)
    st.markdown("#### Load-bearing committee-readiness control")
    ready_status, ready_weight = st.columns(2)
    ready_status.metric("Committee-ready action", readiness["status"])
    ready_weight.metric("Committee-ready active-risk budget", f"{readiness['allowed_weight']:.0%}")
    if readiness["status"] == "APPROVE":
        st.success(readiness["reason"])
    else:
        st.warning(readiness["reason"])
    with st.expander("Interface contract and reversal trigger"):
        st.dataframe(
            [
                {"Field": "Ticker and legal issuer", "Value": f"{issuer['ticker']} — {issuer['legal_name']}"},
                {"Field": "Research model version", "Value": signal["source_model_version"]},
                {"Field": "Signal schema version", "Value": signal["schema_version"]},
                {"Field": "Reversal trigger", "Value": signal["reversal_trigger"]},
            ],
            hide_index=True,
            width="stretch",
        )
    st.caption("The screen is designed to change by issuer: data quality, free-cash-flow history, valuation, drawdown, volatility, and ACWI correlation are recalculated for the ticker entered. A nonzero result is only a research allowance for a separate portfolio rerun, not a trade or investment recommendation.")


def main():
    st.set_page_config(page_title="Racette Investments | Meridian Committee", page_icon="R", layout="wide")
    apply_style()
    if not st.session_state.get("plan_ready", False):
        intake_screen()
        return

    values = plan_values()
    top_left, top_right = st.columns([5, 1])
    with top_left:
        st.markdown("<div class='eyebrow'>Meridian Foundation Reserve Committee workspace</div><h1>Racette Investments</h1>", unsafe_allow_html=True)
    with top_right:
        if st.button("Edit scenario", use_container_width=True):
            st.session_state.plan_ready = False
            st.rerun()
    st.caption("Educational committee-planning tool only; inputs stay in this browser session and are not saved. Not investment, tax, or financial advice.")

    plan_tab, portfolio_view, monitoring_view, issuer_view = st.tabs(["Committee Scenario", "Committee Portfolio", "Stress Test & Monitoring", "Individual Stock Analysis"])
    with plan_tab:
        personal_plan_tab(values)
    with portfolio_view:
        portfolio_tab()
    with monitoring_view:
        monitoring_tab()
    with issuer_view:
        issuer_overlay_tab(values)


if __name__ == "__main__":
    main()
