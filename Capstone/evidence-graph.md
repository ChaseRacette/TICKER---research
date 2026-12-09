# Capstone Evidence Graph — Racette Investments

## Committee question

Should Racette Investments allow a small direct-stock position in AT&T (`T`), funded from the diversified global-equity sleeve, and should the committee use this system for that limited decision?

## Bottom-line recommendation

**GO WITH NAMED LIMITATIONS.**

The system approved a 5% AT&T test on 2026-12-09 because the financial screen, portfolio rerun, and cited Risk Assessment all cleared. The approval is limited to the stated inputs, a 5% maximum weight, and a required review when new filing or market data arrives. It is not a prediction and it is not an automatic trade.

## Evidence graph

| Claim | Why the committee uses it | Component | Source and date | Meaning of the number | Calculation or output | Test and result | Owner | What would reverse it? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT&T has enough usable public information to screen. | The committee should not act on missing or guessed data. | Company research | SEC company facts and AT&T’s latest 10-K; 10-K filed 2026-02-09. Yahoo Finance completed monthly prices through 2026-11. | SEC financial facts are in U.S. dollars; price history uses completed month-end adjusted closes. | Data-integrity gate: `PASS`. | The app checks for annual revenue, income, cash-flow, capital-spending, share-count, and price-history information. Result: pass. | Chase Racette | A missing 10-K fact, unavailable public price history, or a new filing that materially changes the inputs. |
| AT&T passes the cash-flow value screen at the recorded assumptions. | The direct-stock screen needs a transparent value case. | DCF screen | Public SEC 10-K facts and completed Yahoo Finance price. Run 2026-12-09; price month 2026-11. | Mechanical DCF uses a 10.0% discount rate and 2.5% terminal growth rate. Value and price are U.S. dollars per share. | DCF value: $34.15 per share. Latest completed-month price: $23.10 per share. Valuation gate: `PASS`. | The app requires a positive free-cash-flow history and a 15% margin of safety before valuation passes. Result: pass. | Chase Racette | A new price, new filing facts, or changed DCF assumptions that remove the margin of safety. |
| AT&T’s initial market-risk checks pass. | The committee needs to know whether the stock is unusually risky before testing it in the portfolio. | Company research | Completed monthly price history through 2026-11. | Annualized volatility and correlation are based on historical monthly returns, not forecasts. | Five-year stand-alone volatility: 26.6%. ACWI correlation: 0.19. Monitoring and portfolio-fit gates: `PASS`. | The app checks the stock’s historical drawdown, stand-alone volatility, and relationship to ACWI against its starting screen limits. Result: pass. | Chase Racette | A new history window or price change that causes a monitoring or fit gate to fail. |
| Replacing 5% of global equity with AT&T still meets the portfolio rules. | A stock can pass alone but still hurt the whole portfolio. | Portfolio rerun | Racette core portfolio plus AT&T and public Yahoo Finance completed monthly prices. Run 2026-12-09. | The test replaces exactly 5% of global equity with AT&T. Return and volatility are annualized historical inputs. | Global equity falls from 75% to 70%. Historical-input return: 9.49%. Total volatility: 12.63%. Historical maximum drawdown: -21.87%. | Global-equity minimum, CPI + 5% return objective, and 15% total-volatility ceiling all passed. | Chase Racette | A rerun that drops global equity below 60%, return below CPI + 5%, or total volatility above 15%. |
| The Risk Assessment identifies real company risks without changing financial math. | The committee needs qualitative risks that ratios and price history cannot explain. | Purdue GenAI Risk Assessment | AT&T Item 1A Risk Factors from the 10-K filed 2026-02-09. | The AI receives public risk-factor sentences and code-calculated results. It does not receive API keys or personal account balances. | The accepted assessment cited supply pressure, cost-offset, and international/regulatory risks. Portfolio-fit assessment: `fits_policy`. | Code rejects missing citations, headings, boilerplate, unsupported percentage comparisons, and unauthorized portfolio instructions. The accepted output used three substantive Item 1A sentences. | Chase Racette | An uncited or misleading AI response, a failed output guard, or a human review finding that the AI explanation misstates the filing. |
| The system can be used for this narrow 5% decision, with limits. | The committee needs a system-level decision, not only a stock result. | Integrated app | All components above; end-to-end run completed 2026-12-09. | “GO WITH NAMED LIMITATIONS” means the system is usable only for a small, reviewed satellite test. | Committee-ready action: `APPROVE`; committee-ready active-risk budget: 5%. | The app requires a passing financial screen, passing 5% rerun, and valid cited Risk Assessment. All passed for this AT&T case. | Chase Racette | Any failed gate, rerun failure, missing AI evidence, new 10-K, or material price-data change. |

## Important limits

- The DCF and portfolio results use historical and stated assumptions. They are not predictions.
- The individual-stock result is limited to 5% and funded only from global equity.
- The AI explains filing risks; it cannot change the DCF, pass/fail gates, or portfolio weight.
- The app must be rerun after a new 10-K, a material market-data change, or a changed portfolio policy.
- The committee should pause and review after a 25% portfolio drawdown.

## AI use statement

ChatGPT/Codex helped build and test the system. Purdue GenAI produced a cited qualitative Risk Assessment from public 10-K text. Chase Racette reviewed the AI output, challenged incorrect outputs, and made the final decision.

Educational use only; not investment advice.
