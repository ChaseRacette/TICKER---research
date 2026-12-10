# Racette Investments Research to Portfolio Gateway

## Project idea

Build an investment-management application for the **Meridian Foundation Reserve Investment Committee**. The committee enters a U.S. public-company ticker and the app determines whether that company has earned a small amount of active-risk budget inside the diversified Racette Investments model portfolio. Chase Racette is the portfolio analyst who runs the process and presents the recommendation.

The system does not begin by asking whether a stock is “good.” It asks a more useful committee question:

> Should the portfolio spend part of its active-risk budget on this company, or should the exposure remain in diversified global equity?

The current answer for any ticker is allowed to be **0%**. Missing data, incomplete research, failed model checks, or a portfolio-rule failure must result in an honest `Evidence insufficient`, `Review`, or `Do not allocate` outcome rather than a fabricated recommendation.

## What this builds on

### Project 1 corporate finance work

Project 1 supplies the corporate-finance foundation:

- company and filing research;
- a transparent DCF framework;
- valuation assumptions and scenario analysis;
- model validation, known-answer, bridge, and monotonicity expectations;
- a company action such as `APPROVE`, `WATCH_DEFER`, or `REJECT`; and
- monitoring and reversal conditions.

Microsoft is the initial known case. Its current Project 1 conclusion is `WATCH_DEFER`, so it does not currently earn active-risk budget.

### Project 2 investment-management work

Project 2 supplies the portfolio foundation:

- a 15-year, medium-high-growth mandate;
- a CPI plus 5% nominal planning objective;
- a 15% estimated-volatility ceiling;
- at least 90% liquidity within five business days;
- at least 5% Treasury reserve;
- no more than 15% combined alternatives;
- two transparent baselines beside the constrained Racette recommendation;
- Yahoo Finance monthly-price data, stress tests, monitoring, and stop conditions; and
- personal-planning inputs for investable balance, emergency cash reserve, monthly contribution, goal, horizon, and risk preference.

The current Racette core portfolio remains diversified across Treasuries, investment-grade bonds, global equity, private-credit proxy, and listed infrastructure. A direct-company sleeve is optional; it cannot quietly replace the policy process.

## How the capstone connects the two projects

Project 1 becomes the **corporate component**. Project 2 becomes the **investment-management component**.

The material handoff is a structured issuer signal with:

- ticker and legal issuer identity;
- filing and valuation as-of date;
- company action;
- maximum permitted direct-company weight;
- five evidence-gate results;
- funding source for any direct allocation; and
- reversal trigger and model version.

If every gate passes, the system may propose a 0–5% satellite position. It must be funded by reducing the global-equity sleeve by the same amount, then rerun the portfolio rules. It never adds leverage or silently changes total weights.

## The evidence-gated satellite allocation system

The company must pass all five gates before it earns active-risk budget:

1. **Data integrity** — financial facts, share count, units, currency, dates, and WACC inputs are sourced and consistent.
2. **Model validation** — known-answer, articulation, FCFF-to-FCFE bridge, monotonicity, and base-reset checks pass.
3. **Valuation case** — the DCF uses shared pro-forma drivers and provides transparent downside, base, and upside cases.
4. **Monitoring conditions** — company-specific conditions, such as capex, growth, margins, and cash conversion, remain inside the stated boundaries.
5. **Portfolio fit** — the proposed direct sleeve still passes return, volatility, liquidity, concentration, and alternatives checks.

The gate result has a direct allocation consequence:

| Evidence result | Portfolio instruction |
|---|---|
| A gate is missing, pending, under review, or failed | 0% active-risk budget; keep the diversified global-equity sleeve unchanged. |
| Every gate passes and the company action is approved | A 0–5% direct-company sleeve may be proposed; rerun every portfolio guardrail before a decision. |
| A reversal trigger occurs later | Return the direct-company sleeve to 0% or pause and review, depending on the stated trigger. |

## Ticker input scope

Version one will support **U.S. public companies with a usable SEC 10-K and sufficient price history**.

The app may accept any ticker text, but it must visibly report when the company cannot be analyzed under the evidence standard. Examples include a non-U.S. issuer without a comparable SEC filing, an ETF, a company with too little history, or a filing that does not provide the necessary facts.

The right response to an unsupported ticker is not an AI guess. It is:

> Evidence insufficient. No direct allocation is permitted.

## DCF design for each eligible ticker

For a ticker with adequate filing data, the app will build a transparent DCF rather than producing an unexplained target price.

### Inputs and evidence

- revenue and operating-income history;
- tax rate;
- depreciation and amortization;
- capital expenditures;
- working-capital changes;
- cash, debt, and diluted share count;
- editable growth, margin, reinvestment, WACC, and terminal-growth assumptions;
- every financial fact labeled with source, as-of date, units, and definition.

### Outputs

- downside, base, and upside DCF values per diluted share;
- market-price comparison, clearly labeled with its as-of date;
- enterprise-value to equity-value bridge;
- terminal-value share of enterprise value and explanation;
- base-centered WACC and terminal-growth sensitivity grid;
- a valuation action and the evidence gate that prevents an allocation if the case is incomplete.

The DCF is educational analysis, not a forecast or promise of future returns.

## Load-bearing generative-AI component

Generative AI will be the **filing-to-evidence analyst and explanation layer**.

After the app retrieves the permitted filing material and deterministic calculations, the AI will create a structured issuer evidence card. It may:

- extract relevant filing facts and label their source section or excerpt;
- identify missing facts, mismatched dates, inconsistent units, and open questions;
- summarize the bullish and bearish evidence;
- explain the DCF cases, evidence gates, and portfolio-fit result in plain English;
- produce a user-specific explanation based on the entered horizon, risk preference, goal, and current Racette allocation; and
- run a skeptic pass that looks for contradictions or shared dependencies.

AI is load-bearing because the app relies on it to transform an unstructured filing into a cited, readable issuer evidence card for a newly entered company. However, AI cannot create evidence by assertion. The system must block a direct allocation when the AI cannot connect a claim to the retrieved evidence or when a deterministic validation check fails.

The final implementation will preserve the AI prompt, model/version, structured response, citations, and an accepted, corrected, or rejected review record. An API key will be stored as a Streamlit secret and never committed to GitHub.

## What the user should experience

1. The user enters personal planning inputs and starts the Racette workspace.
2. The user enters a ticker to evaluate as a possible satellite holding.
3. The app retrieves the available price and filing evidence, then states the data limitations clearly.
4. The app shows the DCF inputs, cases, sensitivity, and evidence-gate table.
5. The app tests 0%, 2.5%, and 5% direct-company scenarios funded from global equity.
6. The app produces a generative explanation tailored to the user’s policy inputs and current portfolio.
7. The user receives a clear decision, the reason for it, the evidence used, and the condition that would reverse it.

## Expected output

The final output should be a concise committee-quality decision card, supported by expandable evidence. It should state:

- the ticker, issuer, data sources, as-of dates, and model version;
- the DCF downside, base, and upside range compared with the market price;
- which of the five evidence gates passed, failed, or remain under review;
- the recommended active-risk budget: 0%, 2.5%, or 5%;
- the exact effect on the Racette portfolio and whether the revised portfolio passes every guardrail;
- a plain-English generative explanation of why that recommendation fits or does not fit the user’s horizon, risk preference, and objective;
- the monitoring metrics and reversal trigger; and
- an educational-use and not-investment-advice notice.

Example of an honest output:

> The company has not earned active-risk budget. The DCF is incomplete because the WACC inputs are not yet sourced and the validation gate is under review. Keep the global-equity sleeve unchanged at this time. Reconsider a 0–5% satellite allocation only after the valuation and validation evidence pass and the portfolio rerun remains inside the volatility and liquidity limits.

## Current build status

The local capstone prototype currently contains:

- the Racette Investments app and portfolio rules from Project 2;
- a structured MSFT issuer signal;
- the five evidence-gate framework;
- a 0% MSFT active-risk-budget result while gates remain open; and
- known-answer interface tests for the Project 1 to Project 2 handoff.

The next build stages are:

1. restore the local Python environment and run the interface tests;
2. create the reusable SEC filing and DCF data pipeline for eligible tickers;
3. add company-specific portfolio-fit scenarios;
4. add the secure generative-AI evidence-card and explanation component;
5. validate the full MSFT known case and a deliberately unsupported ticker case; and
6. complete the evidence graph, interface audit, failure budget, cold run, and final committee package.

This is coursework and educational analysis, not investment advice.
