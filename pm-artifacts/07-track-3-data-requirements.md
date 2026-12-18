# Data Requirements: Finding Steady Supplier Overcharges (Track 3)

**Methodology:** CPMAI Phase II, Data Understanding
**Date:** 2026-12-17
**Status:** Draft for review by the data owners
**Follows:** [Scope Statement](07-track-3-scope-statement.md) and [Solution Sketch](07-track-3-solution-sketch.md)
**Builds on:** [Data Inventory](03-data-inventory-and-labeling-plan.md), which holds the full source list and owners

> **Practice case.** The company is fictional and the data is synthetic. The requirements show what a real project would ask for, and what the lab will use instead.

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm with the named owner. **[Judgment]** is a typical ERP pattern. **[Proposed]** needs approval.

## Summary

| The four V's | Supplier report | Practice model |
|---|---|---|
| **Volume:** is there enough? | Yes | **No.** Only 5 overcharging suppliers to learn from |
| **Variety:** do we have the right fields? | Yes in the lab. Unit of measure is missing for real use | Same |
| **Velocity:** is it fresh enough? | Yes, weekly | Yes, weekly |
| **Veracity:** can we trust it? | In the lab, yes. In Oracle, **unproven**: the PO price may have changed since the invoice | Same, and it also needs confirmed outcomes |

**The biggest gap for the model is volume. The biggest worry for real use is veracity.**

## What one row means

The report works at two levels:

- **Invoice line matched to a PO line:** where the price gap is measured. The lab has one line per invoice; real invoices often have several **[Judgment]**.
- **Supplier:** where the decision is made. One supplier is one listing, however many bills are behind it.

**A model learns from suppliers, not invoices.** 5,000 invoices sounds like plenty, but for this question the lab has 100 examples, and only 5 are overcharging.

## Volume

| Requirement | Why | Have today |
|---|---|---|
| 12 months or more of invoices | The report took 3 to 7 months to list each supplier | 15 months **[Practice data]** |
| Every invoice, no sampling | A sample would break up the repeated pattern | All 5,100 in the harder batch |
| At least 50 overcharging suppliers for training (approved) | With 5, one supplier moves the result by 20 points | 5 |
| At least 20 more in a sealed batch for the Day 9 test (approved) | One supplier then moves the result by 5 points | 0 |

## Variety

| Field | Used for | Typical Oracle source **[Judgment]** | Owner |
|---|---|---|---|
| Supplier number | Grouping bills | AP_INVOICES_ALL | AP Manager |
| Invoice number, line and date | Order of bills, and tracing back to Oracle | AP_INVOICES_ALL, AP_INVOICE_LINES_ALL | AP Manager |
| Billed quantity and unit price | Price gap, and its value in dollars | AP_INVOICE_LINES_ALL | AP Manager |
| PO price **on the invoice date** | What we agreed to pay | PO_LINES_ALL, PO_LINE_LOCATIONS_ALL | Procurement Manager |
| Hold history | Leaving out bills AP is already working | AP_HOLDS_ALL | AP Manager |
| Unit of measure and currency | Preventing false price gaps | Invoice and PO lines | Oracle Lead |
| Review outcome and reason | Proof of which listings were real | New review log | AP Manager |

**Supplier size** is needed only for the fairness check. It must never be used to list a supplier.

**Leave out:** bank details, tax IDs, contact names and invoice images. The report does not need them.

## Velocity

| Requirement | Target |
|---|---|
| Refresh | Weekly, after the match rules have run |
| Age of data when the report is read | 7 days or less |
| PO price | Saved with every extract, because Oracle keeps only today's value **[Judgment]** |
| Review outcome | Logged within 5 working days of the review **[Proposed]** |

## Veracity

| Check | Pass mark **[Proposed]** | If it fails |
|---|---|---|
| Invoice count and total tie to Oracle's invoice register | Exact match | Stop the run |
| Each invoice line has a PO price | 98% or more | List the gaps. Never treat "cannot check" as "fine" |
| No invoice line appears twice | 0 repeats | Stop the run |
| Unit of measure matches the PO | 100% of lines used | Leave the line out and report it |
| PO price agrees with the signed contract, on a sample of 50 PO lines | 48 of 50 or more | Fix PO prices before using the report |

**The last check matters most.** If PO prices are out of date, the report will list honest suppliers. Run it before anything is built. Owner: Procurement Manager.

## Where the data is kept

| Need | Real project | Lab |
|---|---|---|
| Storage | Approved, access-controlled location. No laptop or email copies | Local folder and private git repository |
| Access | Named people, reviewed each quarter, removed at project close | One person |
| Retention | Agreed with the Data Protection Officer | Synthetic, so no limit |
| Version record | Each result names the extract it used | Seed and settings saved in each script |

## New data for Day 8

The lab needs new synthetic batches. These settings must be **fixed before any model is built**, so the data is not shaped to help a model win. **Approved by the sponsor on 2026-12-17 (practice role).** Any later change needs a new approval and a recorded reason.

| Setting | Today | Day 8 |
|---|---|---|
| Overcharging suppliers | 5 in one batch | 50 for training, 20 sealed |
| Overcharged bills per supplier | Always 20 | 5 to 30, chosen at random |
| Overcharge rate | 1.0% to 1.9%, one fixed rate per supplier | Same |
| Start of the overcharging | Spread over the whole period | Half start partway through |
| Honest suppliers | Normal small price differences | Same |
| Underlying invoices | Same batch reused | New ones for each batch |

**Added on 2026-12-17, before any batch was made (approved by the sponsor, practice role):**

| Setting | Today | Day 8 | Reason |
|---|---|---|---|
| Invoices per batch | 5,000 | 20,000, with every other count scaled by 4 so all rates stay the same | At 5,000, only 35 of 100 suppliers had 30 or more bills that could be overcharged, so 50 overcharging suppliers at 5 to 30 bills each did not fit, and overcharged bills would have been about 18% of all invoices |
| Suppliers per batch | 100 | 400 | Keeps about 50 bills per supplier, the volume the report's 20% cutoff was tuned on. With 100 suppliers, each would send about 200 bills, and the test would no longer be a fair repeat of the Day 7 result |

**Why vary the number of bills?** Today every overcharging supplier has twice the number the report needs. With 5 to 30, some suppliers will fall below the cutoff, so the report will probably miss some. That is a fairer test of both.

## Known limits

- **Synthetic prices are too clean.** Real gaps also come from currency, rounding, surcharges and agreed price changes.
- **The share of overcharging suppliers is made up.** Results in dollars depend on it.
- **In real life there is no answer key.** Only the review log can show which listings were true, and it says nothing about suppliers never listed. Review a few unlisted suppliers each quarter to estimate what is missed.

## Decisions

1. **Sponsor:** approve the Day 8 data settings before any model work starts. **Approved 2026-12-17.**
2. **Oracle Lead:** confirm that the PO price on the invoice date can be captured, and add unit of measure.
3. **Procurement Manager:** agree to check 50 PO prices against contracts.
