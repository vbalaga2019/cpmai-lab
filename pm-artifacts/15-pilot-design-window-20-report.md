# Pilot Design: One Run of the Window 20 Report on Past Invoices (Track 3)

**Methodology:** CPMAI Phase V, Model Evaluation
**Date:** 2026-12-18
**Status:** Decision rules and freight condition approved by the sponsor on 2026-12-18 (practice role). Analyst time, the money test and data access are still open. The run is allowed by the [Day 9 gate](07-track-3-phase-1-2-gates.md) only once every condition is met
**Related:** [Model card](14-model-card-window-20-report.md) | [Data requirements](07-track-3-data-requirements.md)

> **This lab cannot run the pilot.** Its scope is synthetic data only, and the pilot needs real invoices. This document shows how the run would be done. Numbers marked **[Judgment]** are placeholders for the named owner to confirm.

## The question

**On real invoices, how many listed suppliers are really overcharging, and is the money worth the review time?** Synthetic data cannot answer this, because we chose how many suppliers overcharge.

## What happens

| When | Step | Who |
|---|---|---|
| Before | All conditions below are met, and the decision rules are approved | Sponsor |
| Day 0 | Run the unchanged report once on the last 12 months of invoices. Save the list, the date and the predictions, and lock them | AP Manager |
| Days 1 to 30 | Check 30 listed suppliers, picked at random if there are more, and 20 random suppliers that were **not** listed. Compare the PO price with the signed contract and record the outcome and reason | AP analyst |
| Day 30 | Check the listed suppliers' new invoices: are they still 1% to 2% over the PO? | AP analyst |
| Day 30 | Confirm the dollars, compare with the locked predictions, and decide | Finance Controller, sponsor |

- **The analyst is not told which suppliers were listed,** so the list cannot influence the check.
- **No supplier is contacted and no payment is held or changed because of the list alone.** A confirmed overcharge goes to the Procurement Manager.

## Conditions before the run

| # | Condition | Owner | Source |
|---|---|---|---|
| 1 | At least 48 of 50 sampled PO prices agree with the signed contract | Procurement Manager | Day 7 gate |
| 2 | The PO price on the invoice date can be captured | Oracle Lead | Day 7 gate |
| 3 | Unit of measure is in the extract | Oracle Lead | Day 7 gate |
| 4 | An AP analyst is named, with time protected | AP Manager | Day 7 gate, hours changed below |
| 8 | Freight is its own field, not part of the unit price | Oracle Lead | Approved 2026-12-18, after the [drift test](../LEARNINGS.md) |

Conditions 5 to 7 in the gate memo were for the practice model and are done.

**Condition 4 needs more time than approved.** 50 checks at 1 hour each is about 50 hours in 30 days, or about 12 hours a week. The gate protects about 2 hours a week, which covers only 8 or 9 checks. At $45 an hour, 50 checks cost about $2,250 **[Estimate]**.

## Predictions, locked before the run

| Question | Prediction | Reason |
|---|---|---|
| Share of listed suppliers that are real overchargers, against 63% in the sealed test | Less (sponsor, 2026-12-18) | Real overchargers are probably rarer in real invoices |
| The same share, as a number | 30% (sponsor, 2026-12-18) | Falls in the 25% to 49% band: no weekly use |
| Confirmed overcharge in 12 months, in dollars | To be set before Day 0 | |

## Decision rules, set before the run

Approved by the sponsor on 2026-12-18 (practice role).

| Share of checked listings that are real | Decision |
|---|---|
| 50% or more | Take weekly use back to a gate, if the money test below also passes |
| 25% to 49% | No weekly use. Consider a yearly run, if the money test passes |
| Below 25% | Stop the report |

**Money test:** the overcharge the report could stop in a year, after the half that might be recovered anyway **[Estimate]**, must be more than the cost of the reviews. At 25% real, each real case takes four reviews, or $180, so it must involve more than $360 of stoppable overcharge.

**Stop the run early if** any supplier is contacted, or any payment is held, because of the list alone.

**A good result is not a go-live.** The report missed its speed target in the sealed test (32.1% paid before listing, against 24%). Weekly use still needs a new gate decision, and any changed rule needs a newly sealed batch.

## What gets reported

- Real and wrong listings, in total and **by supplier size**. Larger honest suppliers were wrongly listed more often in both test batches.
- Why each wrong listing happened: out-of-date PO price, freight, unit of measure, agreed price rise or other.
- Overcharges found among the 20 suppliers that were not listed.
- Minutes per check, to test the 1-hour planning figure.

## Limits

- **30 checks give a rough answer.** If 8 of 30 are real (27%), the true share could plausibly be anywhere from about 14% to 44%.
- **20 unlisted suppliers can reveal only a large problem.** Finding none would not prove the report misses nothing.
- **A contract check needs a contract.** Suppliers without one are recorded as "cannot confirm", not as honest.

## Decisions needed

1. **Sponsor:** approve the decision rules, and condition 8. **Approved 2026-12-18.**
2. **AP Manager:** can an analyst have about 12 hours a week for 30 days? If not, how many checks are possible?
3. **Finance Controller:** confirm the money test and the 50% recovery assumption.
4. **Data Protection Officer:** approve the extract, and who can see the list.
