# Capstone Validation Register

This register reports checks that a reviewer can rerun. It distinguishes a correct known answer from a live-market result, which may change as new prices arrive.

## 1. Portfolio-engine known answer

**Question:** Does the engine calculate the return objective and mandate verdict correctly on fixed, hand-checkable inputs?

| Fixed input | Value |
| --- | ---: |
| Treasury reserve weight and return | 5% at 2% |
| Investment-grade bonds weight and return | 10% at 4% |
| Global equity weight and return | 80% at 10% |
| Private credit weight and return | 0% at 8% |
| Listed infrastructure weight and return | 5% at 6% |
| CPI + 5% planning objective | 7.50% |

**Hand calculation:** `(5% × 2%) + (10% × 4%) + (80% × 10%) + (5% × 6%) = 8.80%`.

**Expected result:** 8.80% return and a `pass` mandate verdict.  
**Actual result:** 8.80% return and a `pass` mandate verdict.

The test then lowers every sleeve return by three percentage points. Its expected and actual result is 5.80% and a `fail` mandate verdict. This confirms that the displayed verdict now includes the CPI + 5% return objective rather than checking only weights, liquidity, alternatives, and volatility.

**Rerun command:**

```powershell
python -m unittest Capstone/test_portfolio_engine.py -v
```

## 2. Unavailable-ticker edge case

**Question:** Does the app avoid a false approval when it cannot retrieve usable price or filing information for a requested ticker?

**Input:** An unavailable ticker was entered in the Individual Stock Analysis tab on 2026-12-10.  
**Expected result:** No DCF, portfolio rerun, or approval; instead, an honest unavailable-data result.  
**Actual result:** The app displayed an unavailable result and did not issue a recommendation.

This is the intended behavior. Missing public information is an evidence gap, not a reason to invent a valuation or approve a holding.

## 3. Independent AI comparison

The same cited AT&T Item 1A Risk Factors evidence was reviewed by Purdue GenAI and a second system, OpenAI Codex (GPT-5), on 2026-12-10. The comparison and disposition are recorded in [independent-ai-comparison.md](independent-ai-comparison.md).

## 4. Live Microsoft filing-reader regression check

**Problem found:** The deployed app previously deferred Microsoft (`MSFT`) with “The 10-K did not yield enough readable text for a guarded AI brief.” Microsoft’s SEC HTML-to-text rendering split the heading `RISK FACTORS` into `RIS K FACTORS`.

**Fix tested:** The reader now recognizes common Item 1A spacing, punctuation, and split-letter variations while rejecting short table-of-contents entries.

**Expected result:** A live Microsoft request should reach the guarded Purdue GenAI Risk Assessment rather than fail at the filing-text retrieval step.  
**Actual result:** On 2026-12-10, the deployed app successfully generated the MSFT Risk Assessment after the fix.

This confirms the repair for the observed Microsoft filing format. It does not claim that every possible SEC filing layout will work; unexpected formats still defer safely and require a tested reader rule.
