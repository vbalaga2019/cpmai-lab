# Gate Memo: Invoice Exception Model, Acceptance Criteria and Go/No-Go

**Methodology:** CPMAI Phase V, Model Evaluation
**Date:** 2026-12-17
**Status:** Approved by the sponsor on 2026-12-17 (practice role): no-go
**Model:** Classifier v0.1, the Day 5 decision tree (Track 1)
**Follows:** [Phase IV decision memo](05-build-buy-prompt-decision.md)

> **Practice case.** The company is fictional and the data is synthetic. The real project closed at Phase II, so this gate practices the method. It does not reopen the project.

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm with the named owner.

## Decision

**No-go. Do not pilot or deploy the model. Keep the match rules.**

The model is accurate, but it makes the same decisions as the rules we already own. It would cost about $65,000 in the first year and save nothing **[Estimate]**.

## When the criteria were set

**Only criterion 1 was written before the final test.** It was committed to the repo on December 12, before the sealed batch was opened. The other criteria were written today, after the results were known, so they explain the decision but are weaker evidence. The no-go rests on criterion 1 alone.

## Acceptance criteria and results

| # | Criterion | Pass mark | Result | Met? |
|---|---|---|---|---|
| 1 | **Beats the rules on sealed data** | Misses fewer exceptions **and** wrongly holds no more good invoices | Tie on 5,000 invoices: both missed 0 and wrongly held 1 **[Practice data]** | **No** |
| 2 | **Pays for itself** | Net savings above $0 a year after running costs | -$15,000 a year at all 17 thresholds from 0.10 to 0.90 **[Estimate]** | **No** |
| 3 | **Catches enough problems** | 99% of exceptions or more | 99.9% (899 of 900) **[Practice data]** | Yes |
| 4 | **Wastes little clerk time** | 99% of holds are real problems, or more | 99.9% (899 of 900) **[Practice data]** | Yes |
| 5 | **Fair to small vendors** | Their good invoices are not wrongly held more often than large vendors' | 0 of 948 small, 1 of 1,587 large. Too few errors to prove it **[Practice data]** | **Not proven** |
| 6 | **Holds up on messy invoices** | Costs no more in mistakes than the rules | 51 more missed and 208 fewer wrongly held, so about $7,900 worse per 5,000 invoices, at $200 a miss and $11.25 a false alarm **[Estimate]** | **No** |
| 7 | **Works on real invoices** | Beats the rules on one month of real invoices | Not tested | **No** |

**Criteria 1, 2 and 7 are essential.** Missing any one of them is a no-go, whatever the accuracy.

Criteria 2 to 5 use a batch that had already been used in earlier tests. Criterion 6 uses a messy copy of it, and the share of messy invoices is a guess.

## What the results mean

- **High accuracy did not make it useful.** Criteria 3 and 4 pass easily, but the match rules score the same.
- **The threshold does not matter here.** The model is almost always near-certain, so moving the threshold changes no decisions. 0.10 is a tie-break only.
- **The data favored the rules.** Every planted overcharge was at least 3% over the order, and the rules hold anything above 2%. Real invoices may be less clear-cut.

## Decision history

| Date | Decision |
|---|---|
| December 11 | Phase IV: keep the rules |
| December 12 | Sealed test opened once: keep the rules |
| December 17 | CFO challenge (role play): pilot rejected. One test of the price limit approved instead |
| December 17 | Phase V gate: no-go, approved by the sponsor |

## What happens next

1. **Run the approved price limit test** on one month of real invoices: up to 120 hours, about $5,400 **[Estimate]**. Nothing is held, and the CFO's four conditions apply. Owner: project manager, with AP and Procurement.
2. **Check every bill on the PO before releasing a quantity hold.** This catches the resent $11,779 bill that both the rules and the model missed in an earlier batch. Owner: AP Manager.

## What would reopen this decision

All three would be needed:

1. The real-invoice test shows a loss that a change to the rules cannot fix.
2. That loss is clearly more than the $15,000 yearly running cost.
3. Acceptance criteria, including the dollar value of each mistake, are approved by the Finance Controller **before** a new model is tested on a newly sealed batch.

## Sponsor decision

| Decision | Recommended | Sponsor's decision | Date |
|---|---|---|---|
| Deploy or pilot classifier v0.1 | No-go | Approved: no-go | 2026-12-17 |
| Use these criteria, set in advance, for any future model | Approve | Approved | 2026-12-17 |
