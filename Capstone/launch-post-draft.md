# A stock can look attractive and still be wrong for a portfolio

*A product story draft for the Racette Investments Capstone Project. Publication is optional. This is educational content, not investment advice.*

An individual company can have an appealing valuation and still be a poor fit for the portfolio that would own it.

That became the central design problem for my Racette Investments Capstone Project. I built the system for the Meridian Foundation Reserve Investment Committee, a hypothetical committee that needs a disciplined way to consider a small individual-stock sleeve without weakening the rules that protect its diversified reserve portfolio.

The system connects two questions that are often treated separately:

1. Does the company pass a transparent company-level review?
2. If the portfolio replaces part of its global-equity allocation with that company, do the portfolio’s rules still hold?

The first question uses public SEC company facts, completed-month price history, and a mechanical discounted-cash-flow model. The second reruns the entire portfolio when a company receives a proposed 5% sleeve funded directly from global equity. It then tests the adjusted portfolio’s historical-input return, estimated volatility, drawdown, and policy constraints.

This matters because a company cannot be treated as “extra” return added to a portfolio. Funding a new holding requires changing something already in the portfolio. In this system, the maximum individual-stock allowance is 5%, and it always comes from global equity.

The project also includes a stress control for the global-equity return assumption. The core portfolio needs at least an 8.25% global-equity assumption to reach its 7.5% planning objective under the saved scenario. At an 8.00% assumption, the projected current-allocation return drops to 7.31%, so the system pauses any individual-stock pilot rather than allowing more active risk.

Generative AI has a narrow, guarded role. Purdue GenAI reads selected, cited public Item 1A Risk Factors sentences and produces a short risk explanation. It cannot change the valuation, evidence gates, portfolio weight, or committee action. I added that boundary after challenging an early AI response that confused a company disclosure with the committee’s own 5% portfolio rule.

The committee recommendation is not “buy every approved stock.” It is to run a six-month, no-automatic-trades pilot. Each monthly review needs a saved input snapshot, valid filing citations, and passing portfolio guardrails. If a guardrail fails, the process pauses for review.

The larger lesson is simple: good investment technology should make its evidence, assumptions, limitations, and stopping rules visible—not just give an answer.

**AI disclosure:** I used ChatGPT/Codex to help build, test, and document the system, and Purdue GenAI for guarded summaries of cited public 10-K risk text. I chose the policy, reviewed the outputs, and made the recommendation myself.
