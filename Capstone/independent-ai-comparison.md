# Independent AI Comparison — AT&T Risk Assessment

**Date:** 2026-12-10  
**Purpose:** Compare two independent AI systems on the same public AT&T 10-K risk evidence. This comparison does not let either system alter the DCF, portfolio calculations, evidence gates, or permitted 5% weight.

## Shared source evidence

Both systems were limited to these three sentences from AT&T's latest 10-K, filed 2026-02-09, Item 1A Risk Factors:

1. “Inflationary and supply pressures may continue into the future and could have an adverse impact on our ability to source materials.”
2. “Our attempts to offset these cost and supply pressures, such as through increases in the selling prices of some of our products and services, may not be successful.”
3. “Our international operations increase our exposure to political instability, to changes in the international economy and to regulation on our business, and these risks could offset our expected growth opportunities.”

## System 1 — Purdue GenAI Studio

| Field | Record |
| --- | --- |
| System/model | Purdue GenAI Studio, configured model `gpt-oss:120b` |
| Run date | 2026-12-09 |
| Prompt protocol | Application prompt in `Project 2/ai_evidence_brief.py`; JSON-only response, selected sentences only, no outside knowledge |
| Output kept | It identified supply/sourcing, cost-offset, and international/regulatory risks. It concluded that the 5% satellite fit policy only when combined with the code-enforced cap and successful portfolio rerun. |
| Output corrected | Earlier outputs incorrectly treated a filing statement as proof of the code-enforced 5% cap and compared stand-alone stock risk with portfolio risk. Those claims were rejected and guarded against in code. |

## System 2 — OpenAI Codex (GPT-5)

| Field | Record |
| --- | --- |
| System/model | OpenAI Codex, GPT-5 |
| Interaction date | 2026-12-10 |
| Exact review prompt | “Using only the three quoted AT&T Item 1A Risk Factors sentences below, identify the specific risk each sentence directly supports. State whether these filing sentences alone can establish that a 5% AT&T satellite fits a portfolio policy. Do not use outside facts, calculate any valuation, or add risks not stated in the sentences.” |
| Output | “The first sentence directly supports supply and materials-sourcing risk. The second directly supports the risk that price increases or other cost-offset measures may fail. The third directly supports political, economic, and regulatory risk related to international operations. None of the filing sentences alone establishes that a 5% AT&T satellite fits a portfolio policy; that requires the portfolio’s own weight cap and a portfolio rerun.” |

## Comparison and disposition

| Question | Purdue GenAI | OpenAI Codex | Decision |
| --- | --- | --- | --- |
| Do the three sentences support the named operating risks? | Yes | Yes | **Accepted.** The systems agreed, and each claim is directly traceable to a quote. |
| Can a 10-K sentence prove the 5% weight cap or full portfolio fit? | Early Purdue output incorrectly suggested this; later guarded output separated filing evidence from code rules. | No; it requires code-enforced policy and portfolio rerun. | **Corrected.** The application now makes that separation explicit. |
| May qualitative AI alter valuation, volatility, or allowed weight? | No under the app guard. | No; the supplied evidence does not calculate those values. | **Accepted.** Deterministic code remains load-bearing for those values. |

## What I learned from the comparison

The two systems agreed on the direct filing risks but the comparison reinforces a boundary: an AI can explain what a company disclosed, while code and portfolio policy must decide allocation, return, and risk limits. I retained only quote-supported qualitative risks and rejected any statement that made the 10-K appear to prove a portfolio rule.
