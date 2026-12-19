# Model Card: Window 20 Supplier Report (Track 3)

**Methodology:** CPMAI Phase V, Model Evaluation
**Date:** 2026-12-18
**Status:** **Not approved for weekly live use.** One run on past invoices is allowed once five conditions are met
**Owner:** AP Manager (owns the report and its cutoff)
**Decision record:** [Track 3 gate memo](07-track-3-phase-1-2-gates.md)

> **Practice case.** The company is fictional and the data is synthetic. **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm.

**In one sentence:** this report lists suppliers who repeatedly bill slightly over the PO price, so that an AP analyst can check them against the contract. It is a fixed counting rule, not AI. It has a model card because it influences how suppliers are treated.

## Approved and prohibited uses

| Use | Status |
|---|---|
| One run on past invoices, as a review list for AP | **Allowed once conditions 1 to 4 and 8 are met** (below). See the [pilot design](15-pilot-design-window-20-report.md) |
| Weekly live use | **Not approved** (sponsor, practice role, 2026-12-18) |
| Contacting a supplier because of the list alone | **Prohibited.** An analyst checks the contract first; contact is the Procurement Manager's decision |
| Holding, blocking or changing a payment | **Prohibited** |
| Rating suppliers, or ending a contract | **Not designed or tested for this** |

**Conditions still open:** (1) at least 48 of 50 sampled PO prices agree with the signed contract; (2) the PO price on the invoice date can be captured; (3) unit of measure is in the extract; (4) an AP analyst is named, with about 2 hours a week protected; (8) freight is its own field, not part of the unit price. Numbers follow the gate memo.

## Known limits

- **A listing is a reason to look, not proof.** In the sealed test, 11 of the 30 suppliers listed (37%) were honest **[Practice data]**.
- **The list gets less reliable if overcharging is rare.** With 4 overchargers among 400 suppliers and the same error rates, only about 1 listed supplier in 4 would be a real case (illustration).
- **Some suppliers are listed late.** One was listed after 98% of its overcharge had been paid.
- **It needs history.** A supplier with fewer than 5 suspicious bills is never listed, so new and low-volume suppliers are mostly invisible to it.
- **It trusts the PO price.** If the PO is out of date, it lists suppliers who did nothing wrong.
- **It looks for one pattern only:** passed bills priced 1% or more over the PO. It does not look for duplicates, short deliveries or overcharges below 1%.
- **It has never seen real invoices.**

## How it works

A **suspicious bill** is one the match rules let through, priced 1% or more over the PO (the rules hold price gaps above 2%). A supplier is listed when its last 20 bills include **5 or more suspicious bills, and they are 20% or more of those bills**. A supplier with fewer than 20 bills is judged on the bills it has.

**Data used:** supplier, invoice date, PO price, billed price, quantities received and the duplicate check. **Left out:** bank details, tax IDs, contact names and invoice images.

**Why a listing can be explained:** the analyst can be shown the exact bills, dates and price gaps that caused it.

## Results

Tested once on a sealed batch of 20,400 invoices and 400 suppliers. The rule, targets and prediction were committed before opening. All figures are **[Practice data]**.

| Measure | Development batch | **Sealed test** | Target |
|---|---|---|---|
| Overcharging suppliers found (recall) | 48 of 50 (96%) | **19 of 20 (95%)** | All: **missed** |
| Overcharge paid before listing | 24.1% | **32.1%** | 24% or less: **missed** |
| Honest suppliers wrongly listed | 8 of 350 (2.3%) | **11 of 380 (2.9%)** | 3% or less: met |
| Listed suppliers that were real (precision) | 48 of 56 (86%) | **19 of 30 (63%)** | None set |

The development batch was used to choose the 20-bill window, so its results flatter the report. The sealed test has only 20 overcharging suppliers, so each one moves recall by 5 points.

## Fairness by supplier size

| Honest suppliers wrongly listed | Development batch | Sealed test | Five later batches |
|---|---|---|---|
| Small | 1 of 199 (0.5%) | 1 of 197 (0.5%) | 1.5% |
| Medium | 1 of 87 (1.1%) | 5 of 113 (4.4%) | 5.9% |
| Large | 6 of 64 (9.4%) | 5 of 70 (7.1%) | **15.0%** |

**Larger honest suppliers are wrongly listed more often every time, and the rate varies a lot.** Plan for the highest figure, not the sealed test alone. A likely reason is that they send more bills, so the rule has more chances to list them. No fairness target was set for the report. The contract check before any contact is the main protection.

**A 3% limit in every size group is possible, at a price.** Asking for 5, 6 or 7 suspicious bills (small, medium, large) met it on the five later batches. It found 90 of 100 overchargers instead of 98, and 43.9% of the overcharge was paid before listing instead of 28.9% **[Practice data]**. The rule has not been changed.

## Ownership and change

| Topic | Who or what |
|---|---|
| Cutoff and reviewer | AP Manager |
| Is it a real overcharge? | AP analyst, after checking the contract |
| Any change to the rule | Needs a newly sealed batch and a new gate decision. The current sealed batch is spent |
| To reconsider weekly use | The run on past invoices shows a loss worth the review time, and any changed rule passes on a newly sealed batch |

**Evidence:** rule in `notebooks/29_window_test.py`; sealed test in `notebooks/33_open_day9_batch.py`; result in `data/day8_sealed/opened.json`; later fairness batches in `notebooks/36_fairness_limit.py`.

## Open questions

1. **Finance Controller:** are the targets right for this report? They were first written for a model, and "find all" may not be realistic for a rule that needs 5 suspicious bills.
2. **AP Manager:** what share of wrong names on a list is acceptable before analysts stop trusting it?
3. **Sponsor:** should there be a fairness limit by supplier size before any live use?
