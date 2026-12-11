# Capstone AI Component Pointer

## Required load-bearing generative-AI component

**Component:** Guarded ticker-specific Risk Assessment using Purdue GenAI Studio, configured model `gpt-oss:120b`.

**Primary implementation:** [`Project 2/ai_evidence_brief.py`](../Project%202/ai_evidence_brief.py)

| Code location | Role |
| --- | --- |
| `latest_10k_excerpts` | Retrieves public SEC filing text and isolates a substantive Item 1A Risk Factors section; safely defers when that evidence cannot be read. |
| `_prompt` | Limits the AI to selected public filing sentences and code-calculated screen/rerun context. |
| `create_evidence_brief` | Makes the Purdue GenAI call only after the deterministic screen is available. |
| `validate_brief` | Requires a structured response and checks that each AI quote appears verbatim in the supplied filing evidence. |
| `committee_readiness` | Prevents AI from overriding a failed financial gate or failed 5% portfolio rerun. |

## Why it is load-bearing

Code cannot itself turn the cited filing sentences into a concise, ticker-specific explanation of the qualitative company risks a committee should monitor. Purdue GenAI performs that explanatory work. The app requires the resulting cited Risk Assessment before the committee-readiness control can clear a separately reviewed stock sleeve.

## Validation evidence

- [AI evidence validation](ai-evidence-validation.md): source guard, rejected outputs, and accepted AT&T example.
- [Independent AI comparison](independent-ai-comparison.md): Purdue GenAI versus OpenAI Codex on the same AT&T Item 1A sentences.
- [Validation and AI use record](validation-and-ai-use.md): named tools, dates, checks, limitations, and disposition.
- [Validation register](validation-register.md): MSFT filing-reader regression test and unavailable-ticker edge case.

## Boundary

The component receives only selected public 10-K excerpts and code-calculated screen/rerun context. It does not receive personal financial information. It cannot set the DCF, evidence gates, allocation, portfolio return, volatility, drawdown, or committee action. A failed retrieval, missing quote, malformed output, failed deterministic gate, or failed portfolio rerun produces a defer/watch result rather than an AI override.
