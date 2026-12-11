# Capstone Manifest — Meridian Foundation Reserve Investment Committee

**Committee decision:** **GO WITH NAMED LIMITATIONS** — consider a six-month, no-automatic-trades pilot of the Racette Investments screening process. Any individual-stock sleeve is limited to 0%–5% and funded only from global equity.

**Primary user:** Meridian Foundation Reserve Investment Committee  
**Portfolio analyst:** Chase Racette  
**Repository:** [ChaseRacette/TICKER---research](https://github.com/ChaseRacette/TICKER---research)  
**Live application:** [Racette Investments](https://racette-investments.streamlit.app/)

## Start here

| Item | Location | What a reviewer learns | Status |
| --- | --- | --- | --- |
| Plain-English guide and launch instructions | [Capstone README](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/README.md) | What the app does, who uses it, policy rules, and how to run it | Complete |
| Pilot terms | [Pilot charter](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/pilot-charter.md) | Six-month scope, success conditions, and pause rules | Complete |
| Committee recommendation | [Committee decision](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/committee-decision.md) | Current action, allocation range, and reversal triggers | Complete |

## Evidence, validation, and reproducibility

| Item | Location | What it proves | Status |
| --- | --- | --- | --- |
| Evidence chain | [Evidence graph](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/evidence-graph.md) | Claims, data sources, calculations, tests, and reversal conditions | Complete |
| System-boundary check | [Interface audit](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/interface-audit.md) | The issuer, price, DCF, portfolio, and AI components use consistent identifiers and units | Complete |
| Main risks | [Failure budget](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/failure-budget.md) | The three problems most likely to reverse the AT&T decision | Complete |
| Known-answer, edge-case, and independent-AI checks | [Validation register](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/validation-register.md) | Fixed math check, unavailable-ticker behavior, and a two-system AI comparison | Complete |
| Detailed Purdue-versus-Codex comparison | [Independent AI comparison](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/independent-ai-comparison.md) | What each system agreed on, what was corrected, and why | Complete |
| Guarded Purdue GenAI validation | [AI evidence validation](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/ai-evidence-validation.md) | Cited-risk guard, challenged outputs, and accepted AT&T example | Complete |
| Consolidated validation and AI-use record | [Validation and AI use](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/validation-and-ai-use.md) | Tests, data sources, named AI uses, independent checks, AI challenge, and remaining Locked Changed-Input limitation | Complete, with disclosed locked-record limitation |
| Current global-equity stress | [Stress result](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/global-equity-stress-result.md) | An 8.00% global-equity assumption causes a pause because it misses the 7.50% objective | Complete |
| Frozen current-market inputs | [2026-12-10 input snapshot](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/snapshots/racette-input-snapshot-2026-12-10.json) | Raw prices, price-series types, calculated inputs, policy settings, and decision results | Complete |
| Test suite | [Capstone tests](https://github.com/ChaseRacette/TICKER---research/tree/main/Capstone) | Automated checks for portfolio math, issuer controls, and AI guards | Complete — 19 tests passed locally on 2026-12-10 |
| Deployed-app acceptance | [Release checklist](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/release-checklist.md) | Six core live-app paths, including approval, safe deferral, snapshot, stress, and filing-reader behavior | Complete — all six paths passed on 2026-12-10 |

## Application source

| Component | Location |
| --- | --- |
| Streamlit interface | [Project 2/app.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/app.py) |
| Portfolio math and data retrieval | [Project 2/portfolio_engine.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/portfolio_engine.py) |
| Issuer research and mechanical DCF | [Project 2/issuer_research.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/issuer_research.py) |
| Individual-stock screen | [Project 2/issuer_overlay.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/issuer_overlay.py) |
| Guarded Purdue GenAI Risk Assessment | [Project 2/ai_evidence_brief.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/ai_evidence_brief.py) |
| Snapshot generator | [Project 2/input_snapshot.py](https://github.com/ChaseRacette/TICKER---research/blob/main/Project%202/input_snapshot.py) |

## Capstone-only extensions

| Item | Location | What it proves | Status |
| --- | --- | --- | --- |
| Launch-post draft | [Launch-post draft](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/launch-post-draft.md) | A Substack-ready product story explaining the decision problem, controls, AI boundary, and pilot | Complete; publication optional |
| AI-component pointer | [AI component pointer](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/ai-component-pointer.md) | File/functions for the required generative-AI component, its guardrails, and its validation evidence | Complete |

## Required videos and corrected transcripts

| Video | Location | Corrected transcript | Duration / timestamp index |
| --- | --- | --- | --- |
| Video 1 — system evolution and AI challenge | [YouTube](https://www.youtube.com/watch?v=4ZEXV3egm0w) | [Video 1 transcript](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/transcripts/video-1-transcript.md) | 3:35. 00:28 purpose; 00:35 Project 1/2 connection; 01:19 new controls; 02:42 AI challenge and correction. |
| Video 2 — code walkthrough | [YouTube](https://www.youtube.com/watch?v=koEjGXCcecg) | [Video 2 transcript](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/transcripts/video-2-transcript.md) | 6:27. 00:29 architecture; 01:24 stress test; 02:27 portfolio engine; 03:14 issuer/DCF; 03:56 AI guard; 04:54 regression test; 05:37 limitation. |
| Video 3 — committee presentation | [YouTube](https://www.youtube.com/watch?v=RrYqw1hoLjI) | [Video 3 transcript](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/transcripts/video-3-transcript.md) | 6:44. 00:49 pilot recommendation; 01:32 data/snapshot; 02:48 AT&T case; 04:54 5% rerun; 05:53 stress; 06:44 committee ask. |

## How to reproduce the checks

From the repository root:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s Capstone -p "test_*.py" -v
python -m streamlit run "Project 2\app.py"
```

The live app needs public Yahoo Finance and SEC data. A later run can use different current inputs, which is why each committee decision must retain a new dated input snapshot.

## Honest limitations and remaining work

- The documented cold run is a self-check, not an independent classmate or committee-member run. It is preserved in [cold-run-record.md](https://github.com/ChaseRacette/TICKER---research/blob/main/Capstone/cold-run-record.md).
- The direct-stock decision is a bounded research allowance, not an automatic trade or a promise of future return.
- The AT&T example uses historical inputs and public filing evidence. It must be rerun after material price changes or a new 10-K.
- The filing reader recognizes common Item 1A layouts but may defer on an unusual SEC machine-readable format. It deliberately does not guess at a section; any new format needs a tested reader rule.
- The pilot has not completed six monthly reviews, so the process remains a pilot rather than an adopted investment process.
