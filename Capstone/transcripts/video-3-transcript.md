# Capstone Video 3 — Committee presentation

**Presenter:** Chase Racette  
**Video:** [YouTube](https://www.youtube.com/watch?v=RrYqw1hoLjI)  
**Transcript:** Corrected from the platform-generated captions for names, software names, finance terms, tickers, and punctuation.

**00:01** Hello, my name is Chase Racette. This is my third and final video for my Capstone Project. As a disclosure, I used ChatGPT/Codex to help build, test, and document this system, and Purdue GenAI to summarize cited public 10-K risk text. However, I reviewed the outputs, chose the investment policy, and made this recommendation myself. This is an educational project, not investment advice.

**00:28** These are representative inputs for the Meridian Foundation, not its actual assets. I am using a $25 million investable balance, a $3 million cash emergency fund, a $74 million desired final portfolio value, a $0 planned monthly investment, a 15-year duration, and medium-high growth risk preference.

**00:49** I run the Committee Scenario, which brings up the four tabs discussed in the other videos. My recommendation is to approve a six-month pilot of the Racette Investments screening process for the Meridian Foundation Reserve Investment Committee. The purpose is to determine whether a company can earn a small place in the committee’s diversified portfolio without weakening the portfolio rules. This is a controlled pilot, not an automatic trading system. No individual stock can receive more than a 5% sleeve.

**01:19** That sleeve must be funded by reducing global equity by the same amount. The process pauses if a financial gate, portfolio guardrail, data-quality check, or AI-evidence check fails.

**01:32** The system combines public SEC company facts, a transparent mechanical DCF, and live completed-month market data from Yahoo Finance. Yahoo Finance data refreshes at most every six hours, or sooner when the Refresh live data button is selected. The system tests the portfolio’s return objective, volatility ceiling, liquidity floor, alternatives cap, and global-equity minimum.

**02:01** It also saves a reproducible snapshot of the exact inputs behind the decision. This button lets the committee save the current inputs so it can later identify what inputs led to a decision.

**02:18** Purdue GenAI is used in the Individual Stock Analysis tab’s Risk Assessment to read cited public text from each company’s 10-K. It cannot change the DCF, portfolio weight, evidence gates, or committee action.

**02:48** For an individual-stock example, I use AT&T.

**02:52** I enter the ticker and select Research Ticker. The first result is the five evidence gates. The app checks company data quality, model validation, valuation, monitoring conditions, and portfolio fit. In this saved example, the DCF under the valuation case was about $34.15 per share, compared with a latest completed-month price of about $23.10. The company passed the evidence gates, shown in the status column.

**03:18** The Evidence Gate Analysis appears after I run the Risk Assessment below. This is where Purdue GenAI uses public 10-K text. I confirm that I understand I am asking AI to review the filing text, then select Generate Guarded Filing Brief.

**03:56** The Risk Assessment identifies cited risks from AT&T’s 10-K. It can defer if it cannot confidently read the Item 1A Risk Factors section. The system is designed to stop instead of guessing or using unrelated filing text.

**04:24** The app gives an AI risk summary of items to monitor from AT&T’s SEC filing, its confidence level, and any permitted implication. It also lists the source claims below, and the SEC filing link is available for review.

**04:54** In “What happens if we add it?”, the app replaces 5% of the global-equity portion with AT&T and reruns the full portfolio. In the saved example, the portfolio’s historical-input return was 9.49%, estimated total volatility was 12.63%, below the 15% limit, and historical maximum drawdown was -21.87%, inside the 25% review trigger. At the bottom, the committee-ready result is approval for a maximum 5% AT&T sleeve funded directly from global equity.

**05:53** There are important limits. These returns are historical inputs, not forecasts. On the Stress Test & Monitoring tab, the global-equity return assumption is a new control. If it falls below the break-even level of 8.25%, the system pauses the individual-stock pilot because the core portfolio may no longer meet its 7.5% objective.

**06:22** If I move the assumption to 7.5%, the result changes from pass to pause because it is below break-even. A new 10-K or material price change requires the company screen and portfolio rerun to be repeated.

**06:44** My ask is that the Meridian Foundation Reserve Investment Committee approve this six-month pilot under the stated limits: no automatic trades, a maximum 5% sleeve, saved input snapshots, valid filing citations, and a pause whenever a guardrail fails. At the end of six clean monthly reviews, the committee can decide whether to adopt, revise, or end the process. Thank you.
