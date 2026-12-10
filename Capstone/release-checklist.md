# Capstone Release Checklist

**Check date:** 2026-12-10  
**Environment:** deployed Racette Investments Streamlit application  
**Confirmation:** Chase Racette completed the checks below in the live app.

| Critical path | Expected behavior | Observed result | Status |
| --- | --- | --- | --- |
| Committee scenario | The app opens with Meridian Foundation Reserve Committee labels and accepts scenario inputs. | The committee scenario screen opened and proceeded to the dashboard. | PASS |
| Portfolio reproducibility | The Committee Portfolio tab offers a downloadable JSON snapshot. | The reproducible-input download control was visible and worked. | PASS |
| Decision-critical stress | Lowering global-equity return below its break-even point pauses the individual-stock pilot. | At an 8.00% global-equity assumption, the current allocation showed 7.31%, below the 7.50% objective, and displayed PAUSE AND REVIEW. | PASS |
| Approved-company route | A passing company can reach a bounded, cited individual-stock result. | AT&T (`T`) produced an approved, capped 5% satellite result through the guarded workflow. | PASS |
| Microsoft filing route | A split-word SEC Item 1A heading does not stop the Risk Assessment. | Microsoft (`MSFT`) successfully generated a cited Risk Assessment after the reader update. | PASS |
| Honest error route | An unavailable ticker does not produce a DCF, portfolio rerun, or approval. | The app showed an unavailable result and issued no recommendation. | PASS |

## Release conclusion

All six critical user paths passed in the deployed app. The application is ready for the documented six-month committee pilot, subject to its stated limits: no automatic trades, a maximum 5% individual-stock sleeve, saved decision inputs, valid filing citations, and a pause whenever a guardrail fails.

## Known limitation

This is a release check performed by the portfolio analyst. It is not an independent cold run by a classmate or committee member. That remaining limitation is disclosed in the [cold-run record](cold-run-record.md) and [Capstone manifest](manifest.md).
