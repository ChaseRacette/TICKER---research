# Interface Audit — Racette Investments

## Why this matters

The app connects several pieces: SEC filing facts, Yahoo Finance prices, a DCF screen, a portfolio rerun, and a Purdue GenAI Risk Assessment. This audit checks that the pieces are talking about the same company, time period, units, and portfolio weight.

## Interface checks

| Interface | What should happen | What the app does | What could go wrong | How the app handles it |
| --- | --- | --- | --- | --- |
| Ticker and company | The ticker entered by the user must identify the same company in SEC data and price data. | For `T`, the app identifies AT&T Inc. and uses its SEC CIK and Yahoo Finance price history. | A ticker could be missing, delisted, or point to a different share class. | The app stops if the SEC mapping or enough aligned price history is missing. |
| Company filing date | The latest 10-K must be clearly dated. | The AT&T risk text came from the 10-K filed 2026-02-09. | A reviewer could mistake filing information for current market information. | The app labels the filing date separately from the price month. |
| Market-price date | The price must be a completed month-end observation, not an unfinished current month. | The AT&T run used a latest completed price month of 2026-11. | A partial month could make historical return and volatility inputs inconsistent. | The app drops the current partial month before calculating returns. |
| Currency and scale | SEC facts, DCF value, and price must use understandable units. | SEC facts are U.S. dollars; DCF and market price are U.S. dollars per share; portfolio weights are percentages. | Millions of dollars, dollars per share, and percentages could be mixed up. | The app labels DCF and price as per-share dollars and displays portfolio values as percentages. |
| Frequency | Filing facts are annual; portfolio prices are monthly; return and risk outputs are annualized. | The app uses annual 10-K facts for the DCF and completed monthly adjusted closes for historical return and volatility. | A monthly return could be mistaken for an annual return. | The app labels the results as historical-input annual return and simulated total volatility. |
| Price basis | The DCF price comparison needs a clear price basis. | The app uses Yahoo Finance adjusted close when available. | Dividends and splits could make price history misleading if an unadjusted series is used. | The app requests adjusted close and falls back to close only when adjusted close is unavailable. |
| 5% funding rule | An individual stock must be funded from global equity, not added on top of the portfolio. | The AT&T rerun reduces global equity from 75% to 70% and adds a 5% AT&T sleeve. | Weights could add to more than 100%, or global equity could fall below its 60% minimum. | The rerun checks the global-equity minimum and keeps the total allocation at 100%. |
| Portfolio risk | The 15% ceiling applies to the whole portfolio, not the stock by itself. | The AT&T rerun calculates total portfolio volatility of 12.63%. | A reviewer could compare AT&T’s stand-alone 26.6% volatility directly with the 15% portfolio limit. | The app explains that the full rerun—not the individual stock number—tests the 15% rule. |
| AI evidence | The AI must explain public filing risks without changing the investment math. | Purdue GenAI receives selected Item 1A risk-factor sentences and code-calculated results. | The AI could cite a heading, invent a risk, or confuse the 5% cap with filing evidence. | Code rejects headings, boilerplate, missing citations, unsupported percentage comparisons, and unauthorized portfolio instructions. |
| Model versions and ownership | A reviewer needs to know which model produced an answer and who reviews it. | The app shows a research model version and includes the filing date, while Chase Racette owns review and the final decision. | A later result could be mistaken for the original run. | The README, validation record, and accepted-output file preserve the key dates and results. |

## End-to-end interface test

### Prediction before the test

Change the ticker from `T` to `MSFT`.

**Expected direction:** The screen should change from an approved 5% AT&T test to a Microsoft rejection if Microsoft’s DCF valuation gate does not pass. The AI Risk Assessment should not be able to overturn that failed financial gate.

### What happened

| Step | AT&T (`T`) | Microsoft (`MSFT`) |
| --- | --- | --- |
| Financial screen | Approve | Reject |
| Valuation gate | Pass | Fail |
| Maximum direct-stock allowance | 5% | 0% |
| AI authority | Explains filing risks and portfolio fit | Can explain risks, but cannot change the failed valuation gate |
| Final direction | Eligible for the 5% rerun and committee review | No direct-stock allowance |

### What this proves

The ticker changes the public facts, DCF result, gates, and portfolio allowance. The AI layer does not simply agree with the code or rescue a failed company. It is a separate qualitative step with limits.

## AI contradiction and repair

The first AT&T AI output incorrectly said the filing needed to confirm the portfolio’s 5% cap. That was wrong because the app enforces the 5% cap in code. The student challenged the output, verified the difference, and added a guard that rejects this claim.

Later outputs also tried to use SEC headings and corporate-history text as risk evidence. The source route was repaired so the AI now receives the real Item 1A Risk Factors section. Details are in [ai-evidence-validation.md](ai-evidence-validation.md).

## Result

The important interfaces were checked. The main remaining limitation is that all results depend on the stated DCF assumptions and the public data available on the run date. Rerun the app when a new 10-K is filed, market data changes materially, or the portfolio policy changes.
