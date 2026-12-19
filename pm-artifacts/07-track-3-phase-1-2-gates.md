# Gate Memo: Steady Supplier Overcharges (Track 3)

**Methodology:** CPMAI Phase I (Business Understanding) and Phase II (Data Understanding)
**Date:** 2026-12-17
**Status:** Approved by the sponsor on 2026-12-17 (practice role). Conditions 5 to 7 are done; 1 to 4 and 8 are still open. Phase V result for the report added 2026-12-18: no-go for weekly live use
**Supporting documents:** [Scope](07-track-3-scope-statement.md) | [Solution sketch](07-track-3-solution-sketch.md) | [Team plan](07-track-3-team-and-skills-plan.md) | [Data requirements](07-track-3-data-requirements.md)

> **Practice case.** The company is fictional and the data is synthetic. These results test the method. They are not evidence for funding.

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm with the named owner.

## Decisions

| | Supplier report (no AI) | Model |
|---|---|---|
| **Phase I:** is it worth doing? | **Go** | **No-go for funding. Go as practice only** |
| **Phase II:** is the data good enough? | **Conditional go** | **Conditional go as practice only** |

**In one sentence:** proceed with the report once PO prices are proven, and build the model only to practice the method.

## Phase I: is it worth doing?

**The problem is real in our test data.** The match rules missed all 100 steady overcharge bills, because each was inside the 2% tolerance **[Practice data]**.

**The report addresses it without AI.** It found all 5 overcharging suppliers, and wrongly listed 3 of 95 honest ones **[Practice data]**.

| Yearly value, scaled to 60,000 invoices | Amount |
|---|---|
| Overcharges the report stops | About $30,800 |
| After allowing for the half we might recover anyway **[Estimate]** | About $15,400 |
| Less 96 supplier reviews at 1 hour and $45 **[Estimate]** | About $4,300 |
| **Left before setup and report upkeep** | **About $11,100** |

Setup is about 24 to 32 working days across the team **[Estimate]**. This value depends on a made-up share of overcharged bills (about 2%), so measure the real share before counting on it.

**The model does not pay.** The report leaves about $14,400 a year unsaved, after the same recovery allowance. Even a perfect model would cost more than that: about $15,000 a year to run, plus $50,000 to build **[Estimate]**.

| Phase I question | Report | Model |
|---|---|---|
| Is the problem clear and measured? | Yes | Yes |
| Is AI needed? | No | Not shown: a simple count finds all 5 |
| Does the value exceed the cost? | Yes, if the 2% share holds | No |
| Are scope, owners and success criteria agreed? | Sponsor approved. AP Manager and Finance Controller still to confirm | Same |

## Phase II: is the data good enough?

| Question | Report | Model |
|---|---|---|
| **Volume:** is there enough? | Yes | No. 5 overcharging suppliers, and training needs 50 |
| **Variety:** are the fields there? | Yes in the lab. Unit of measure is missing for real use | Same |
| **Velocity:** is it fresh enough? | Yes, weekly | Yes, weekly |
| **Veracity:** can we trust it? | Not proven. Oracle may show today's PO price, not the price on the invoice date | Same, and real use also needs confirmed review outcomes |

## Conditions

**Before the report is used on real data**

| # | Condition | Owner |
|---|---|---|
| 1 | At least 48 of 50 sampled PO prices agree with the signed contract | Procurement Manager |
| 2 | The PO price on the invoice date can be captured | Oracle Lead |
| 3 | Unit of measure is added to the extract | Oracle Lead |
| 4 | An AP analyst is named, with about 2 hours a week protected | AP Manager |
| 8 | Freight is its own field, not part of the unit price (added 2026-12-18, after the drift test) | Oracle Lead |

If condition 1 or 2 fails, the report waits. It would accuse honest suppliers.

**Before the practice model is built (Day 8)**

| # | Condition | Owner |
|---|---|---|
| 5 | New batches are made with the approved settings: 50 overcharging suppliers for training and 20 sealed | Project team |
| 6 | The sealed batch is locked before any model is trained, and opened once, on Day 9 | Project team |
| 7 | The report's share-based cutoff (5 bills and 20%) is fixed and tested first | Project team |

**Condition 7 result (2026-12-17, training batch, practice only).** The share over all bills so far missed the targets on new data: 42 of 50 suppliers found and 50% of the overcharge paid before listing. All 8 it missed started overcharging partway through. A share over each supplier's last 20 bills, chosen by a rule written before the run (`notebooks/29_window_test.py`), found 48 of 50 with 24.1% paid before listing and 8 of 350 honest suppliers listed (6 of 64 large). It narrowly misses two targets, so the stop rule does not apply. **Fixed for the Day 9 sealed test: 5 or more suspicious bills, and 20% or more of the supplier's last 20 bills.**

Condition 7 matters because on data we had already seen, that cutoff cut the early loss from 48% to 17% **[Practice data]**. That beats the 24% target set for the model. If it holds on new data, the stop rule in the scope statement applies and the report stands alone.

**Practice model, recorded change (2026-12-17, approved by the sponsor, practice role).** The first run of `notebooks/30_practice_model.py` on the training batch tried score cutoffs from 0.05 to 0.95. None of them wrongly listed 3% or fewer of honest suppliers, so the pre-written rule chose no model version. The best was 0.95: 48 of 50 found, 24.0% paid before listing, and 19 of 350 honest suppliers listed (5.4%) **[Practice data]**. **Reason for the change:** the model's balanced weighting pushes scores upward, so the useful cutoffs are above 0.95. The range was set wrongly. **Change:** add cutoffs 0.96, 0.97, 0.98 and 0.99. The selection rule and the targets are unchanged. Because this change was made after seeing results, the training result flatters the model even more, and only the Day 9 sealed test counts.

**Second run result and decision (2026-12-17).** Still no cutoff qualified. The strictest, 0.99, wrongly listed 11 of 350 honest suppliers (3.1%; the target allows 10), found only 43 of 50, and let 42.2% of the overcharge be paid before listing **[Practice data]**. To match the report on honest suppliers, the model has to be slower and miss more. **Decision (sponsor, practice role): the practice model is stopped.** It goes no further, it is not in the Day 9 sealed test, and no more changes are made to it, because a further change would be tuning until it wins. Day 9 tests only the fixed Window 20 report on the sealed batch. Under the scope statement, the report standing alone counts as a successful result.

## Phase V result: the report on sealed data (Day 9, 2026-12-18)

The fixed Window 20 report was tested once on the sealed batch, after the rule, the targets and the prediction were committed (`notebooks/33_open_day9_batch.py`, record in `data/day8_sealed/opened.json`).

| Measure | Training batch | Sealed batch | Target |
|---|---|---|---|
| Overcharging suppliers found | 48 of 50 | 19 of 20 | All: **missed** |
| Overcharge paid before listing | 24.1% | 32.1% | 24% or less: **missed** |
| Honest suppliers wrongly listed | 8 of 350 (2.3%) | 11 of 380 (2.9%) | 3% or less: met |
| Large honest suppliers wrongly listed | 6 of 64 | 5 of 70 | Reported, no target for the report |

All figures are **[Practice data]**. 11 of the 30 suppliers listed (37%) were honest.

**Decision (sponsor, practice role, 2026-12-18): no-go for weekly live use.** One run on past invoices is allowed, as a review list for AP, once conditions 1 to 4 are met. Condition 8 was added later the same day. The run is described in the [pilot design](15-pilot-design-window-20-report.md).

- **Why no-go:** two of three targets were missed, and the targets do not change after the result is seen.
- **Why one run is still worth doing:** the report found 19 of 20 suppliers on new data, and only real invoices can show how common steady overcharges are.
- **Limits on that run:** an AP analyst checks each listed supplier against the contract. No supplier is contacted, and no payment is held or changed, because of the list alone.
- **To reconsider weekly use:** the run on past invoices shows a loss worth the review time, and any changed rule passes on a newly sealed batch. This batch is spent.

## Main risks of going ahead

| Risk | Response |
|---|---|
| A good practice score is mistaken for a reason to fund the model | Every document states that it is practice. Funding needs a new Phase I decision |
| The real share of overcharged bills is far below 2% | Run the report once on past invoices before building the weekly extract |
| Large suppliers are wrongly listed more often | Report results by vendor size at every gate |

## What would reopen the model case

All three would be needed:

1. Overcharges left after the report are worth clearly more than $15,000 a year on **real** data.
2. The report has been improved and still leaves that loss.
3. The review log holds at least 50 confirmed overcharging suppliers to learn from.

## Sponsor decision

| Decision | Recommended | Sponsor's decision | Date |
|---|---|---|---|
| Phase I, report | Go | Approved as recommended | 2026-12-17 |
| Phase I, model | No-go for funding, go as practice | Approved as recommended | 2026-12-17 |
| Phase II, report | Conditional go (conditions 1 to 4) | Approved as recommended | 2026-12-17 |
| Phase II, model | Conditional go as practice (conditions 5 to 7) | Approved as recommended | 2026-12-17 |
| Phase V, report | No-go for weekly live use; one run on past invoices once conditions 1 to 4 are met | Approved as recommended | 2026-12-18 |
| Pilot decision rules, and condition 8 (freight as its own field) | Approve | Approved as recommended | 2026-12-18 |
