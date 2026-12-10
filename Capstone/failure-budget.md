# Failure Budget — Racette Investments

## Why this exists

No investment screen is perfect. This document names the three problems most likely to change the AT&T decision. These are the risks the committee should spend time checking first.

## The three biggest failure risks

| Priority | What could fail? | Why this is uncertain | What decision could change? | The decisive test | Response and owner |
| ---: | --- | --- | --- | --- |
| 1 | **The DCF value could be too high.** | The screen uses public historical cash flow, a 10.0% discount rate, a 2.5% terminal growth rate, and the latest completed-month price. Small changes in cash flow, price, discount rate, or terminal growth can change the margin of safety. | AT&T could move from `APPROVE` to `REJECT` if the DCF value no longer exceeds price by the required margin. | Rerun the ticker screen after a new 10-K or material price change. Compare the new DCF value and price with the old $34.15 value and $23.10 price. Test a reasonable higher discount rate and lower terminal-growth case. | Chase Racette reruns the screen and records the new assumption, date, result, and action. Do not keep the 5% approval if the valuation gate fails. |
| 2 | **The 5% portfolio rerun could stop passing.** | The AT&T test passed using historical monthly price relationships: 9.49% historical-input return and 12.63% total volatility. Those inputs can change when price history changes, especially because the 15% ceiling is a firm policy rule. | The 5% satellite could move from `APPROVE` to `WATCH/DEFER` if total volatility exceeds 15%, global equity falls below 60%, or historical-input return falls below CPI + 5%. | Rerun the portfolio with the newest completed monthly prices and compare the result across 36-, 48-, and 60-month windows. Confirm that global equity is still at least 60% after funding the stock. | Chase Racette reruns the portfolio before a committee decision and after material market changes. Pause the direct-stock test if any portfolio rule fails. |
| 3 | **The AI could misread or overstate a filing risk, or an unusual SEC layout could prevent retrieval.** | AI language can sound convincing even when it relies on a heading, boilerplate, or an unsupported inference. SEC HTML-to-text formatting also varies by issuer. Earlier AT&T outputs did exactly that and were corrected; Microsoft required a split-letter heading rule. | The committee could receive an unclear or misleading qualitative explanation, or no qualitative explanation at all. The app must defer if the Risk Assessment does not produce valid, cited evidence. | Check each displayed quote against the linked Item 1A Risk Factors text. Run the automated guard tests. Reject or correct any claim that is not directly supported by a substantive SEC sentence. If retrieval fails, inspect the filing format and add a tested reader rule rather than bypassing the guard. | Chase Racette reviews every accepted Risk Assessment. The app rejects uncited output, headings, boilerplate, unsupported percentage comparisons, and unreadable filing sections. If a problem remains, defer the ticker until the explanation is repaired. |

## What the committee should do with this

The current recommendation remains **GO WITH NAMED LIMITATIONS**:

- approve only a 5% maximum direct-stock test;
- fund it only from global equity;
- rerun the DCF and portfolio test after new filings or material price changes;
- keep the 15% portfolio-volatility ceiling and 25% drawdown review trigger; and
- require a reviewed, cited Risk Assessment before treating a screen result as committee-ready.

This is a failure budget, not a claim that the three risks have already happened. It is the short list of checks most likely to change the conclusion.
