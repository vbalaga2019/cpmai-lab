# Data Inventory and Labeling Plan: Invoice Exception Triage

**Methodology:** CPMAI Phase II, Data Understanding
**Date:** 2026-12-10
**Status:** Draft for review by the data owners
**Follows:** [Phase II Gate: Data Feasibility](03-phase-2-data-feasibility.md)

> **Practice case.** The company is fictional and the data is synthetic. Figures test the method and prove nothing about a real company.

**How to read the labels**

- **[Practice data]**: counted from our synthetic data (5,000 invoices and 903 holds, January 2025 to February 2026).
- **[Estimate]**: an assumption, not measured. Confirm with the named owner before relying on it.
- **[Judgment]**: a typical ERP pattern, to be confirmed with the people who do the work.

## Purpose

The Phase II gate recommends closing the triage model case for now and reopening it only if discounts and clean labels are proven. This document lists the data we have, what is missing, and how we would build trustworthy labels.

**Most of this plan is worth doing even if the model never returns.** Chase logging and daily snapshots cost little, and they give AP its first honest measure of where hold effort goes. The checks on top of them are only needed if the model case reopens.

## Decisions requested

1. **Approve the label definitions** below. Owner: AP Manager.
2. **Approve the labeling team, checks and budget** from week 6: about 274 hours and $13,800 in the first year **[Estimate]**.
3. **Name an owner for each data source** in the inventory.

---

# Part 1: Data inventory

## Sources

Oracle table names are typical for Oracle E-Business Suite **[Judgment]**. Confirm them with the Oracle Lead, as Oracle Cloud names differ.

| Source | Practice file | Rows | Typical Oracle source | Used for | Owner |
|---|---|---|---|---|---|
| Invoices | `invoices.csv` | 5,000 | AP_INVOICES_ALL, AP_INVOICE_LINES_ALL | Prices, quantities, dates, invoice numbers | AP Manager |
| Purchase orders | `purchase_orders.csv` | 4,022 | PO_HEADERS_ALL, PO_LINES_ALL | PO price, quantity and date | Procurement Manager |
| Goods receipts | `goods_receipts.csv`, `late_receipts.csv` | 4,799 and 352 | RCV_TRANSACTIONS | Quantity received and when it was posted | Receiving Manager |
| Suppliers | `vendors.csv` | 100 | AP_SUPPLIERS | Vendor name, size and category | Procurement Manager |
| Holds | `hold_history.csv` | 903 | AP_HOLDS_ALL | Hold reason, hold and release dates, release reason | AP Manager |

All row counts are **[Practice data]**.

## Gaps: data we need but do not have

| Missing | Why it matters | Fix | Owner | Due |
|---|---|---|---|---|
| **Whether a hold was chased** | It is the model's outcome. Of 558 holds with no recorded action, 229 (41%) were chased **[Practice data]** | Log every chase (Part 2) | AP Manager | Week 6 |
| **Values as they were on the hold day** | Oracle overwrites PO prices, terms and receipts, so a history extract shows today's values. A model trained on them sees facts it would not have had | Daily snapshot of open holds and their PO and receipt values | Oracle Lead | Week 6 |
| **Dock date** | Without it, a late receipt posting looks like late goods | Record the dock date on the receipt | Receiving Manager | Week 4 |
| **Payment terms and discount on held invoices** | Decides whether the model case reopens | Payment terms report | Finance Controller | Week 1 |
| **Unit of measure on PO and invoice** | Billing in eaches against a PO in boxes cannot be checked today | Add to the extract | Oracle Lead | Week 4 |

## Known quality problems

From the data quality scorecard (`notebooks/04_data_quality.py`) and the Phase II checker (`notebooks/05_data_feasibility.py`).

| Problem | Finding | Response |
|---|---|---|
| Release reason "Other" | 41% of holds **[Practice data]** | Short list of codes, monthly spot check |
| Duplicate invoices | Exact matching finds 3 of 40 known duplicates **[Practice data]** | Match on vendor plus invoice number digits; confirm the rest by review (Part 2) |
| Invoices with no receipt date | 8 invoices, $24,864: goods never came **[Practice data]** | Finance confirms each supplier credit was applied |
| Data passed by hand through Excel | Saving the labeling sheet in Excel changed every date format without warning | Keep labels in a controlled tool, or reformat dates before loading |

The scorecard runs 11 checks. It caught 146 of 146 planted problems in a test file, with no false alarms **[Practice data]**. It cannot see plausible but wrong values, such as a "No" that should be "Yes". Only review against the source finds those.

---

# Part 2: Labeling plan

## Two labels, two methods

| Label | Question | Values | Method |
|---|---|---|---|
| **Hold outcome** (the model's target) | Did this quantity-received hold clear within three days without anyone chasing it? | Yes or No | Logged by AP as it happens, from week 6 |
| **Exception cause** (for testing rules and checks) | Why was this invoice an exception? | clean, price_variance, quantity_short, duplicate | Written rules in code, then people review only what rules cannot decide |

## Why not label by hand

We tested it on 50 invoices (`notebooks/07_label_agreement.py`) **[Practice data]**. Kappa is agreement adjusted for chance: 0 means no better than guessing, 1 means perfect.

| Labeler | Agreement with the answer key | Kappa |
|---|---|---|
| Program manager, by hand, with the definitions | 54% | 0.14 |
| Written rules plus a look at other invoices on the same PO | 98% | 0.95 |
| Labeling every invoice "clean" | 76% | 0 |

The program manager and the rules agreed on 56% (kappa 0.16). An experienced person labeling by instinct scored worse than doing nothing, mostly by not applying the 2% price tolerance. **Rules decide what rules can; people review the rest, with a guide and a calibration round.**

## Definitions to approve

**Chased:** anyone in AP contacted the supplier, Receiving or the buyer about this hold, by phone, email or chat. Automatic system reminders do not count **[Judgment]**. Owner: AP Manager.

**Cleared without help:** released within three calendar days of the hold date, and not chased.

**Exception cause:** follows the match rules. Price variance means more than 2% above the PO price. A price below the PO is not a variance. Quantity short means billed to date is more than received to date.

## Who labels

| Role | People | Labels | Why them |
|---|---|---|---|
| AP clerks who work holds | About 3 **[Estimate]** | Log each chase as it happens | Only they know whether they chased. Logging on the day avoids relying on memory |
| A second AP clerk, rotating | 1 a month | Checks a sample of holds for evidence of a chase in emails and call logs, without seeing the first label | An independent second opinion |
| Senior AP clerk | 1 | Audits a sample of rule-made exception causes against the invoice, PO and receipts | Knows the documents; is not the person who wrote the rules |
| AP Manager | 1 | Settles disagreements; owns the definitions and the guide | The label owner |
| Data Analyst | 1 | Writes and maintains the rules; reports agreement monthly | Keeps measuring separate from labeling |

## How many

At 60,000 invoices a year **[Estimate]**:

| Label | Labeled by | Volume a year | Checked by a person |
|---|---|---|---|
| Hold outcome, quantity-received holds | Logging (chased) or no log (not chased) | About 4,600 holds; about 3,000 chased | 40 a month (480 a year), about 10% |
| Exception cause | Rules | About 10,900 exceptions | 70 a month (840 a year), audited against documents |

**Why 70 a month:** 50 is too few to trust a score. The rules' 98% on 50 invoices could really be anywhere from 90% to 100%. About 200 a quarter narrows that to within 2 points **[Practice data]**.

**Duplicates are not reviewed one by one.** "Same PO, quantity and price" flags about 8.5% of invoices, mostly legitimate equal partial bills **[Practice data]**; reviewing them all would cost about $19,000 a year **[Estimate]**. Instead, a duplicate label is final only 60 days after release. By then most hidden duplicates have pushed their PO over-billed, which the rules can see.

## Resolving disagreements

1. **Keep both labels.** Never overwrite the first label with the second.
2. **The two labelers compare** against the guide within 2 working days. If they agree, record the final label and the reason.
3. **If they still disagree, the AP Manager decides** within 5 working days and records why.
4. **If the guide did not cover the case,** add it as a worked example and recheck earlier labels of the same kind.
5. **The Data Analyst logs every disagreement by type.** A type that keeps recurring triggers recalibration for everyone.

We expect about 10% of checked labels to disagree after calibration **[Estimate]**. The hand test disagreed on 44%, before any guide or calibration.

## Steps

| Step | What | Owner | Due |
|---|---|---|---|
| 1. Labeling guide | One page, with worked examples of hard cases: a price 1% over, a price under the PO, partial billing, a duplicate sent under a new number | AP Manager | Week 1 |
| 2. Calibration | Three clerks label the same 10 holds, compare and settle disagreements, then update the guide | AP Manager | Week 2 |
| 3. Rules for exception cause | Code the written rules and test them on the 50 labeled invoices | Data Analyst | Week 4 |
| 4. Start chase logging | A chase code on the hold in Oracle, entered when the chase happens | AP Manager | Week 6, after the process fixes settle |
| 5. Checks and audit | 40 hold outcomes and 70 exception causes checked each month | AP Manager | Monthly from week 6 |
| 6. Agreement report | Results against the targets below | Data Analyst | Monthly |
| 7. Seasonality check | Compare holds at the first quarter-end with other months | Data Analyst | About month 4 |
| 8. Label set complete | 12 months of logged holds, about 4,600 quantity-received holds **[Estimate]** | AP Manager | About month 14 |

**Why 12 months:** volume is not the limit, as one month gives about 386 quantity-received holds **[Estimate]**. Seasonality is: a year covers each quarter-end once. Labels logged before the process fixes describe a process that no longer exists, so the clock starts at week 6.

## Hours and cost

Rates **[Estimate]**: AP clerk $45 an hour; AP Manager and Data Analyst $60 an hour.

| Item | Basis | Hours a year | Cost a year |
|---|---|---|---|
| Guide and calibration (one-time) | AP Manager 10 hours; 3 clerks x 2 hours | 16 | $870 |
| Chase logging | 250 chased holds a month x 1 minute | 50 | $2,250 |
| Checking hold outcomes | 40 a month x 10 minutes, searching emails and call logs | 80 | $3,600 |
| Rules: build (one-time) and upkeep | Data Analyst 16 hours, then 2 hours a month | 40 | $2,400 |
| Auditing exception causes | 70 a month x 3 minutes | 42 | $1,890 |
| Settling disagreements | About 11 a month x 10 minutes, AP Manager | 22 | $1,320 |
| Monthly agreement report | Data Analyst, 2 hours a month | 24 | $1,440 |
| **Total, first year** | | **274** | **About $13,800** |
| **Each later year** (without one-time items) | | **About 240** | **About $12,000** |

All figures **[Estimate]**. Labeling 12,000 past holds by hand instead would cost about $45,000 and depend on clerks remembering calls from months ago.

**For the business case:** if label checks continue after go-live, about $12,000 a year sits alongside the $15,000 running cost **[Estimate]**. The reopen threshold in the Phase II gate ($15,000 of recoverable discounts a year) should then rise to about $27,000.

## Checking label quality

Targets are set from the 50-invoice test. Each month's report shows every measure.

| Measure | 50-invoice test | Target | If below target |
|---|---|---|---|
| Two people on the same holds (kappa) | 0.16, program manager and rules | 0.8 or more **[Judgment]** | Under 0.6: stop, recalibrate, revise the guide |
| Rule labels against the audit | 98% (kappa 0.95) | 95% or more on 200 a quarter | Find the failing case and fix the rule |
| Each clerk against the rules, where rules decide | 54% | 90% or more | Coach with the guide's worked examples |
| Any labeler against "everything clean" | 76% | Must beat it | Stop that labeler's work until recalibrated |
| Duplicates, after 60 days | Rules found 1 of 2 on the day | Report separately; pool months, as numbers are small | Review the misses for a new rule |

**Always report kappa, not only percent agreement.** Most invoices are clean, so a careless labeler can score a high percentage while missing every exception.

## Risks

| Risk | Response | Owner |
|---|---|---|
| Clerks stop logging when busy, often at quarter-end | Monthly spot check against emails; keep the code list short | AP Manager |
| "Other" becomes the default code | Limit its use and review every "Other" monthly | AP Manager |
| A process change in the window makes earlier labels stale | Record the change date and restart the 12 months if holds behave differently | Data Analyst |
| Labels drift from the definition | Monthly agreement report against the targets in "Checking label quality" | AP Manager |

## Sign-off

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| AP Manager | | | |
| Receiving Manager | | | |
| Oracle Lead | | | |
| Finance Controller | | | |
