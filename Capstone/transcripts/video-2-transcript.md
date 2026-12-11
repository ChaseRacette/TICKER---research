# Capstone Video 2 — Code walkthrough

**Presenter:** Chase Racette  
**Video:** [YouTube](https://www.youtube.com/watch?v=koEjGXCcecg)  
**Transcript:** Corrected from the platform-generated captions for names, software names, file names, finance terms, and punctuation.

**00:01** Hello, my name is Chase Racette, and this is my second video for my Capstone Project.

**00:03** As a disclosure, I used ChatGPT/Codex to help create, test, and document this app, as well as Purdue GenAI to summarize cited public 10-K risk text. I made all policy decisions, reviewed each AI output, and made every final decision myself. This is for educational purposes, not investment advice.

**00:29** This is my Capstone repository for the Meridian Foundation Reserve Investment Committee. The manifest is the starting point for a reviewer. It links the live app, committee decision, validation, tests, saved inputs, AI evidence, and known limitations. The system combines company research, a portfolio engine, and a guarded AI risk assessment. I built it so the committee can trace each decision back to source data, calculations, tests, and a documented limitation.

**00:59** Moving to the code for my Project 2 application: this is the main entry point for the Streamlit application. These lines configure the app and create four views: Committee Scenario, Committee Portfolio, Stress Test & Monitoring, and Individual Stock Analysis. The app is the user-facing layer, but financial calculations and approval controls happen in separate files.

**01:24** In the live app, these are the four tabs I just described. On the Stress Test & Monitoring tab is the main stress test for the portfolio’s largest return driver: global equity. The app lets the committee lower the assumed global-equity return, shows the break-even return, and tests whether the current allocation still reaches 7.5%.

**01:53** I set the assumption to 8.0% as an example. After it calculates, the app shows that the 8.0% global-equity assumption is below the 8.25% break-even point and that the current allocation produces 7.31%, below the 7.5% objective. The app therefore pauses the individual-stock pilot instead of approving more risk, as shown in the result box.

**02:27** Moving to the portfolio engine, expected return calculates the weighted portfolio return. Constraint results check the portfolio rules, including the return objective, sleeve ranges, liquidity, alternatives, and volatility. Recommended portfolio searches for the highest historical-input-return allocation that still passes every rule.

**02:58** The satellite portfolio rerun function runs the individual-stock test. It removes 5% from global equity and replaces it with the researched company. Then it recalculates the whole portfolio rather than treating the stock as extra money.

**03:14** Moving to the issuer research file, this file performs company-level research. It retrieves public SEC company facts and price history, calculates free cash flow, builds a mechanical DCF, and creates five evidence gates. Those gates are data integrity, model validation, valuation case, monitoring conditions, and portfolio fit. If every gate passes, the company can earn only a maximum 5% research allowance. If a gate fails or evidence is incomplete, the system returns reject or watch/defer and keeps the portfolio in diversified global equity.

**03:56** This is the AI evidence brief file. It contains the load-bearing generative-AI component. The app retrieves public Item 1A Risk Factors text from the latest 10-K. These lines define a guarded filing-heading rule and locate a substantive risk section. The reader accepts common formatting variations, including split words, but rejects a short table-of-contents entry.

**04:27** Only after the deterministic company and portfolio work is complete does the app call Purdue GenAI. The AI receives selected public filing evidence and must return a structured response. The response is validated before the app shows it. AI cannot change the DCF, pass a failed gate, choose a stock weight, or override the portfolio rerun. Its job is limited to explaining cited company risks.

**04:54** This is a regression test I added after Microsoft’s filing initially failed. Microsoft’s SEC text split the heading “Risk Factors” into separate pieces. The first test proves that the reader recognizes that split-word format. The second proves that it skips a short table-of-contents entry and uses the real Item 1A section. I then tested the fix and deployed the application. Microsoft now reaches the guarded Risk Assessment and produces cited filing evidence instead of failing at the retrieval step.

**05:37** One honest limitation is that SEC filings do not all convert into machine-readable text in the same way. As in the Microsoft example, headings may be worded or formatted differently. The app handles common variations, but if it cannot confidently isolate the real Item 1A section, it defers instead of guessing. A new format must be added as a tested rule if the app encounters a heading it cannot read.

**06:14** Overall, the system connects transparent company research, portfolio constraints, reproducible market inputs, and a bounded AI risk explanation. The committee can see what produced the decision, what was tested, and what would cause the process to pause.
