# Capstone Video 1 — System evolution and AI challenge

**Presenter:** Chase Racette  
**Video:** [YouTube](https://www.youtube.com/watch?v=4ZEXV3egm0w)  
**Transcript:** Corrected from the platform-generated captions for names, software names, finance terms, and punctuation.

**00:01** Hello, my name is Chase Racette, and this is my first video for my Capstone Project.

**00:05** As a disclosure, I used ChatGPT/Codex to help build, test, and document this app, and Purdue GenAI to summarize cited public 10-K risk text. I made all of the policy choices, reviewed AI outputs, and made the final project decisions. This is educational work, not investment or financial advice.

**00:28** The Meridian Foundation Reserve Investment Committee needs a way to decide whether an individual stock deserves a small place in a diversified portfolio.

**00:35** Building on earlier work, I took company research and DCF-style valuation from Project 1. From Project 2, I took portfolio rules, stress testing, and allocation logic. My Capstone Project connects those pieces.

**00:54** A ticker can receive a maximum 5% sleeve only if it passes both company-level and portfolio-level checks.

**01:03** Originally, I was asking whether a company looked attractive. I soon learned that an attractive company can still be a poor fit for a portfolio. That led me to add a 5% portfolio rerun, the global-equity stress test, and saved input snapshots.

**01:19** The 5% rerun works like this: go to the Individual Stock Analysis tab, enter a ticker, and scroll to “What happens if we add it?” This asks what happens if the committee takes 5% from the global-equity fund and puts it toward one stock. It recalculates the whole portfolio’s return, volatility, drawdown, and policy checks.

**01:52** Moving to the global-equity stress test: under the Stress Test & Monitoring tab, scroll about halfway down to the slider. Global equity is this portfolio’s main return driver, so this test lowers the assumed global-equity return and checks whether the allocation still reaches the 7.5% CPI + 5% objective. This was suggested by the feedback I received on Project 2. Moving the slider shows whether the objective passes or fails.

**02:31** The saved input snapshot is a point-in-time record that lets the committee look back at the exact information that produced the recommendation it saw.

**02:42** One challenge I faced was that an AI output initially said that a company’s filing could not confirm whether the stock stayed within the 5% limit. I checked that claim and found it mixed up a company disclosure with a portfolio rule. A company’s filing can explain business risks, but it cannot confirm a cap created by Meridian’s committee. My code enforces the 5% limit and reruns the full portfolio. I corrected the prompt and added a guard so AI cannot make that claim again.

**03:18** This was important because it kept AI in the role of explaining cited qualitative risks, while the financial and allocation decisions remain controlled by transparent code.

**03:30** The final system does not use AI to decide an allocation. It uses AI only to explain cited company risks, while the code controls the DCF, evidence gates, portfolio rerun, and allowed weight.
