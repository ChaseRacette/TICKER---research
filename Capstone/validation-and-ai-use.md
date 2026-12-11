# Capstone Validation and AI Use Record

**Project:** Racette Investments — Meridian Foundation Reserve Investment Committee workspace  
**Analyst:** Chase Racette  
**Record date:** 2026-12-10  
**Purpose:** Preserve the tests, AI boundary, data limitations, and result checks behind the Capstone recommendation. This is an educational project, not investment advice.

## Decision and system boundary

The committee decision is a limited six-month pilot of a screening-and-review process, not an automatic trade. A company may receive a 0% to 5% research allowance only after it passes deterministic company evidence gates and a 5% portfolio rerun funded from global equity. The full decision and reversal triggers are in [committee-decision.md](committee-decision.md).

Deterministic code calculates the DCF, evidence gates, portfolio weights, return, volatility, drawdown, and committee action. Purdue GenAI may only explain qualitative risks using cited sentences from public SEC Item 1A text. It cannot pass a failed gate, change a DCF, choose a weight, or override the rerun.

## Data and reproducibility

- **SEC company facts and filing text:** public SEC data, retrieved for the selected issuer.
- **Market prices:** Yahoo Finance completed-month price history. The code records whether adjusted or unadjusted closes were available.
- **Dated frozen input artifact:** [2026-12-10 input snapshot](snapshots/racette-input-snapshot-2026-12-10.json). It preserves prices, price-series types, calculated estimates, policy settings, and portfolio results.
- **Limitation:** live Yahoo Finance and SEC data can change. A new committee decision requires a fresh snapshot, a new company screen, and a new portfolio rerun.

## Validation completed

| Check | What I tested | Result and evidence |
| --- | --- | --- |
| Known answer | Fixed hand-calculated portfolio return of 8.80% versus the 7.50% planning objective; then a 5.80% failing case | Passed. The displayed mandate verdict includes the return objective. [Validation register](validation-register.md) and `Capstone/test_portfolio_engine.py`. |
| Edge case | Unavailable ticker in Individual Stock Analysis | Passed. The app deferred without a DCF, rerun, or false approval. [Validation register](validation-register.md). |
| Filing-reader regression | MSFT 10-K had a split `RIS K FACTORS` heading and a short table-of-contents entry | Passed on 2026-12-10. The reader reaches the substantive Item 1A section or safely defers. [Validation register](validation-register.md) and `Capstone/test_ai_evidence_brief.py`. |
| Global-equity sensitivity | Reduced the global-equity assumption from the saved five-year historical input of 10.60% to 8.00% | At 8.00%, the current allocation returned 7.31%, below the 7.50% objective; the system paused the individual-stock pilot. [Stress result](global-equity-stress-result.md). |
| Deployed-app acceptance | Scenario, snapshot, stress, approved AT&T route, safe unavailable-ticker route, and MSFT filing reader | All six paths passed on 2026-12-10. [Release checklist](release-checklist.md). |

## Locked Changed-Input Record status

The global-equity stress above is a completed sensitivity result, **not** presented as a valid Locked Changed-Input Record. It was not preceded by a personally authored, AI-off prediction committed before the run. This limitation is preserved in [global-equity-stress-result.md](global-equity-stress-result.md).

The earlier Project 2 record remains available at [docs/validation-and-ai-use.md](../docs/validation-and-ai-use.md), but it tested a bond-return input in the Project 2 process and is not relabeled as a new Capstone record. I will not represent either result as a Capstone AI-off prediction unless I make a new prediction without AI, commit it before a new, not-yet-run test, run that test with AI closed, and document the actual result.

## Named AI uses, checks, and dispositions

| Tool / model | Date | Material use | What I checked | Disposition |
| --- | --- | --- | --- | --- |
| ChatGPT/Codex, GPT-5 | 2026-12-10 | Code-development help, documentation support, and an independent review of the same AT&T filing sentences | I compared each proposed risk with the supplied filing sentences and checked policy claims against code, not the filing | I retained only direct, quote-supported qualitative risks; I rejected the suggestion that a filing could prove Meridian’s 5% policy cap. |
| Purdue GenAI Studio, `gpt-oss:120b` | 2026-12-09 to 2026-12-10 | Generated a structured, ticker-specific explanation of cited Item 1A risks | `validate_brief` requires the prescribed fields and rejects a quote not found verbatim in the supplied excerpt; deterministic code controls the gates and action | Accepted only after the output guard, source citation check, and portfolio rerun passed. |

### Key AI prompt and guard

The app prompt gives Purdue GenAI only code-calculated screen/rerun results, committee policy context, and selected public Item 1A candidate sentences. It requires a structured response with two to four evidence items, each tied to a supplied sentence. The prompt and guard are implemented in [`Project 2/ai_evidence_brief.py`](../Project%202/ai_evidence_brief.py), especially `_prompt`, `validate_brief`, and `committee_readiness`.

### AI challenge and correction

An early AI output implied that company filing text could establish whether an AT&T sleeve fit the 5% portfolio cap. I challenged that statement because the 5% cap is Meridian’s portfolio policy, not an AT&T disclosure. I corrected the prompt and the local guard so the filing can explain business risks while code enforces the cap and reruns the portfolio. The full evidence is in [ai-evidence-validation.md](ai-evidence-validation.md) and [independent-ai-comparison.md](independent-ai-comparison.md).

## Reflection

AI was useful for turning selected filing sentences into a readable risk summary and for exposing a boundary error that I then checked. It struggled when an SEC filing’s Item 1A formatting was unusual and when it blurred company evidence with portfolio-policy facts. I independently checked portfolio arithmetic with fixed inputs, confirmed that the verdict includes the return objective, tested an unavailable ticker, verified the MSFT reader repair, preserved dated input data, and kept all allocation and decision logic in transparent code.
