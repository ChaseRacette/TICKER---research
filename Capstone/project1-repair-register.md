# Project 1 Repair Register for Capstone Use

## Purpose and boundary

This register preserves Project 1 as a historical submission while documenting the repairs required before its valuation can authorize a direct MSFT allocation in the integrated capstone. A prior result is not silently replaced or treated as newly validated.

**Current capstone treatment:** `WATCH_DEFER` and `maximum_direct_weight = 0%`.

## Repair register

| Priority | Legacy issue | Capstone repair | Acceptance evidence | Decision effect if unresolved |
|---:|---|---|---|---|
| 1 | FCFF DCF forecast does not share a driver lineage with the MSFT pro-forma FCFE forecast. | Rebuild the FCFF forecast from the pro-forma operating, tax, depreciation, capex, and working-capital drivers. Produce an FCFF-to-FCFE bridge that explains remaining convention differences. | A dated run shows matching shared drivers and a documented bridge for every remaining difference. | MSFT stays ineligible for a direct sleeve. |
| 2 | The 8.0% WACC is an unsupported assumption. | Build WACC from dated, cited inputs: risk-free rate, beta, equity-risk premium, cost of debt, tax rate, and capital weights. | Inputs table with source, as-of date, units, formula, and reproduced calculation. | The valuation range is not decision-ready. |
| 3 | The DCF used 7,427m shares while the research identified 7,453m FY2026 diluted weighted-average shares. | Use 7,453m for any value labeled “per diluted share,” or explicitly relabel and reconcile a different denominator. | Filing citation and denominator test. | Do not compare the per-share output to market price. |
| 4 | The WACC/terminal-growth sensitivity grid omitted the 8.0% WACC and 3.5% terminal-growth base case. | Center the grid on the base case and print the base cell. | Grid contains the exact base assumptions and its value matches the headline DCF within rounding. | Do not use the grid to support a valuation range. |
| 5 | Terminal-value concentration was not communicated in the memo. | Print terminal-value share of enterprise value and explain why it increases model risk. | Output and memo both report the same percentage and limitation. | Treat the valuation as highly assumption-sensitive. |
| 6 | No published known-answer reconciliation or validation register existed. | Add a known-answer case plus articulation, bridge, and monotonicity tests. | Test file, expected results, pass/fail output, and validation record. | No model-driven approval of MSFT. |
| 7 | No bounded MSFT driver panel with a base reset existed. | Add bounded controls for the permitted driver ranges and a reset-to-base action. | Visible application output and a test that reset restores the base result. | Do not use interactive results in the committee decision. |
| 8 | Cold-run evidence and live-demo proof were missing. | Complete a README-only cold run and open the capstone committee video with the live application. | Cold-run log, corrected transcript, and accessible video link. | Reproducibility remains a named limitation. |
| 9 | The peer work was P/E based rather than EV based. | Add an EV-based peer multiple only if the required enterprise-value inputs and comparable-company definitions can be sourced consistently. Otherwise state that it is excluded. | Dated sources, consistent EV bridge, and an explicit inclusion or exclusion rationale. | Do not describe peer triangulation as independent EV corroboration. |

## Required test behavior

The repaired model must document these expected behaviors before it changes the issuer-eligibility input:

1. **Known answer:** a fixed published or hand-calculated case reproduces the stated value.
2. **Articulation:** enterprise value bridges to equity value and then to per-diluted-share value with no unexplained residual.
3. **Bridge:** the pro-forma and DCF share the same operating drivers; differences between FCFF and FCFE are itemized rather than labeled only as “different convention.”
4. **Monotonicity:** holding other inputs fixed, higher WACC lowers value and higher terminal growth raises value.
5. **Base reset:** resetting the driver panel restores the stored base output within a defined rounding tolerance.

## Capstone interface contract

| Field | Required convention | Current value |
|---|---|---|
| Issuer | Ticker plus legal issuer identity | MSFT — Microsoft Corporation |
| As-of date | Date of prices, financial facts, and model run must be stated | 2026-09-10 legacy valuation date |
| Action | `APPROVE`, `WATCH_DEFER`, or `REJECT` | `WATCH_DEFER` |
| Maximum direct weight | Decimal portfolio weight, not percent text | 0.00 |
| Funding source | Sleeve reduced to fund a direct holding | Global-equity sleeve, if later approved |
| Model version | Traceable code and evidence version | Project 1 legacy baseline pending repair |
| Reversal trigger | Fact that returns direct weight to zero | Valuation, data, or monitoring repair fails |

## Current committee implication

The committee may consider a pilot of the Racette core process under Project 2 guardrails. It should not approve a direct MSFT allocation until this register’s high-priority repairs pass and the portfolio is rerun with the proposed MSFT sleeve.
