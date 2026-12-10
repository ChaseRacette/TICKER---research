# Racette Investments Capstone

**AI and ownership:** I used ChatGPT/Codex to help build, test, and document the app, and Purdue GenAI to summarize cited public 10-K risk text inside the app. I made the policy choices, reviewed AI output, and made the final project decisions. This is educational work, not investment, tax, or financial advice.

**Committee package:** [Open the Capstone manifest](manifest.md) for every decision, validation, source, and known limitation in one place.

## What this project does

This project asks one question:

> Should Racette Investments add a small position in one individual stock, or keep that money in its diversified global-stock fund?

The app starts with a diversified portfolio. You can enter a U.S. ticker such as `T`, `MSFT`, or `AAPL`. The app reads public company facts, calculates a simple cash-flow value estimate, checks the company against financial rules, and tests what happens when 5% of global equity is replaced with that stock.

It then gives one of three answers: approve, watch/defer, or reject. This is coursework and an educational tool, not investment advice or an automatic trading system.

## Who uses this and who decides

**Primary user:** the Meridian Foundation Reserve Investment Committee.

**Portfolio analyst:** Chase Racette prepares the evidence, runs the application, and recommends an action. The committee decides whether to approve, defer, or end the pilot.

The current request is a six-month, no-automatic-trades pilot of the screening process. A stock sleeve remains limited to 0% to 5% and must be funded from global equity. Adoption requires six clean monthly reviews with saved input snapshots, valid filing citations, and no failed portfolio guardrail. Any failed guardrail, unreproducible input, or unsupported AI evidence pauses the pilot for committee review.

## The portfolio rules

The Meridian committee's model portfolio has a long time horizon and a medium-high-risk mandate. The main rules are:

- Keep at least 60% in diversified global stocks.
- Keep 5% to 15% in Treasury reserves.
- Keep 10% to 25% in investment-grade bonds.
- Keep at least 90% of the portfolio liquid.
- Keep total alternatives at or below 15%.
- Keep estimated total portfolio volatility at or below 15%.
- Aim for CPI + 5% annual return.
- Limit an individual-stock test to 5% of the portfolio.

The app funds an individual stock by reducing the global-stock fund. It never automatically trades.

## How to open the app

### First time only

Open PowerShell in this repository and run:

```powershell
python -m pip install -r requirements.txt
```

### Run the app

Use this one command:

```powershell
python -m streamlit run "Project 2\app.py"
```

Open the local link shown in the terminal. It is usually `http://localhost:8501` or `http://localhost:8502`.

The app needs an internet connection because it uses public SEC and Yahoo Finance data.

## Preserve the decision inputs

Live Yahoo Finance inputs can change. When recording a committee decision, use **Download reproducible decision inputs (.json)** from **My Portfolio**, then save the downloaded file in `Capstone/snapshots/`. It includes the raw completed month-end prices, price-series type for every ticker, calculated inputs, policy settings, and the resulting portfolio verdicts. A reviewer can use that frozen file to see exactly what produced the decision.

## How to use Individual Stock Analysis

1. Start on **Committee Scenario** and enter the planning information.
2. Open **Individual Stock Analysis**.
3. Enter a U.S. ticker and click **Research Ticker**.
4. Read the five evidence gates and the **Evidence Gate Analysis**.
5. Review **What happens if we add it?** This tests replacing 5% of global equity with the stock.
6. Generate the **Risk Assessment** if Purdue GenAI is configured.
7. Read the final **Committee-ready action**.

The app can approve a stock only when the financial checks pass, the 5% portfolio rerun passes, and the cited AI Risk Assessment says the stock fits the policy.

## What the five evidence gates mean

| Gate | Plain-English question |
| --- | --- |
| Data integrity | Do we have enough usable public filing and price data? |
| Model validation | Does the company have usable cash-flow information for the value estimate? |
| Valuation case | Does the value estimate leave enough room compared with the market price? |
| Monitoring conditions | Does the stock’s historical drawdown need extra caution? |
| Portfolio fit | Is the stock’s risk and relationship to global stocks within the app’s starting limits? |

## Purdue GenAI Risk Assessment

The Risk Assessment is the generative-AI part of this project.

It reads public sentences from the company’s **Item 1A Risk Factors** section of its 10-K. It explains two to four key risks and shows the exact SEC sentences it used.

The AI does not calculate the DCF, change financial gates, or choose the portfolio weight. Python code does those jobs. The AI helps with something simple code cannot do well: reading and explaining qualitative company risks.

The app rejects an AI response if it is missing citations, uses a heading instead of a real risk sentence, makes unsupported percentage comparisons, or tries to make an unauthorized portfolio decision.

### Filing-format limitation

The reader recognizes common SEC Item 1A heading formats, including extra punctuation and split-letter text created by SEC HTML conversion. It still may not recognize every issuer's machine-readable filing layout. If it cannot confidently isolate a substantive Item 1A section, it defers with an unavailable result rather than sending guessed or unrelated text to Purdue GenAI. A human reviewer can then inspect the 10-K and decide whether to add a tested format rule.

To use the Risk Assessment, create a Purdue GenAI Studio API key and save it locally in `.streamlit/secrets.toml`:

```toml
GENAI_API_KEY = "your-purdue-key"
GENAI_MODEL = "gpt-oss:120b"
```

Never upload or commit this file to GitHub.

## Example: AT&T

On 2026-12-09, the app tested AT&T (`T`) as a 5% satellite position.

- The five financial evidence gates passed.
- The 5% portfolio rerun produced 9.49% historical-input return.
- Simulated total portfolio volatility was 12.63%, below the 15% limit.
- Historical maximum drawdown was -21.87%, inside the 25% review trigger.
- The committee-ready result was **approve up to 5%**, funded from global equity.

This is a historical-input screen, not a prediction of future returns.

## Checking the project

Run the automated checks with:

```powershell
python -m unittest discover -s Capstone -p "test_*.py" -v
```

The tests check that:

- a failed financial screen cannot be overridden by AI;
- a 5% rerun that breaks the volatility limit is deferred;
- uncited AI claims are rejected;
- SEC headings are rejected as evidence; and
- the AI cannot confuse the company filing with the portfolio’s 5% cap.

## Important files

| File | What it is |
| --- | --- |
| `Project 2/app.py` | The Streamlit app people use. |
| `Project 2/portfolio_engine.py` | The portfolio math and 5% satellite rerun. |
| `Project 2/issuer_research.py` | The public SEC and price-data screen for each ticker. |
| `Project 2/ai_evidence_brief.py` | The guarded Purdue GenAI Risk Assessment. |
| `Capstone/evidence-graph.md` | The committee claims, sources, tests, owners, and reversal triggers. |
| `Capstone/interface-audit.md` | The check that data, dates, units, prices, and portfolio weights match across the system. |
| `Capstone/failure-budget.md` | The three risks most likely to reverse the committee decision and the tests that address them. |
| `Capstone/cold-run-record.md` | The README-only run record and space for an independent reviewer’s result. |
| `Capstone/committee-decision.md` | The final committee recommendation, allocation range, conditions, and reversal triggers. |
| `Capstone/ai-evidence-validation.md` | The record of AI outputs that were challenged and corrected. |
| `Capstone/validation-register.md` | Reported known-answer, edge-case, and independent-AI checks. |
| `Capstone/release-checklist.md` | The deployed-app acceptance record for the six critical user paths. |
| `Capstone/snapshots/` | Dated raw-input and decision JSON records used to make committee decisions. |
| `Capstone/accepted-ai-output-atandt-2026-12-09.md` | The accepted AT&T Risk Assessment example. |
| `Capstone/project1-repair-register.md` | Remaining repair work from the original Microsoft Project 1 model. |
