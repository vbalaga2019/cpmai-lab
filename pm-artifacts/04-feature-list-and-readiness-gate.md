# Phase III Gate: Feature List and Modeling Readiness

**Methodology:** CPMAI Phase III, Data Preparation
**Date:** 2026-12-11
**Status:** Draft for sponsor decision
**Follows:** [Phase II Gate: Data Feasibility](03-phase-2-data-feasibility.md) and the [Data Inventory and Labeling Plan](03-data-inventory-and-labeling-plan.md)

> **Practice case.** The company is fictional and the data is synthetic. Figures test the method and prove nothing about a real company.

**How to read the labels**

- **[Practice data]**: counted from our synthetic data (5,000 invoices dated January 2025 to March 2026, and 903 holds).
- **[Estimate]**: an assumption, not measured. Confirm with the named owner before relying on it.
- **[Judgment]**: a typical ERP pattern, to be confirmed with the people who do the work.

## Decisions requested

1. **Do not fund a Phase IV model build.** Keep the $50,000 build budget **[Estimate]** unspent, as the Phase II gate recommended.
2. **Accept the feature list below** as the starting specification if the case reopens on real data.

**Why:** the data is prepared well enough to train a model, but the model adds nothing to the match rules AP already has.

| Job for AI | Best result on later invoices or holds | What it had to beat | Verdict |
|---|---|---|---|
| **Find** exceptions | 99.7% accurate, 1 of 175 exceptions missed **[Practice data]** | Match rules: also 99.7%, with the same three mistakes **[Practice data]** | No gain |
| **Predict** which quantity-received holds clear within three days without a chase | Best group: 17 of 25 (68%) **[Practice data]** | 95% target | Far short |

The second result compares simple groups of holds. No full model was trained for that job.

---

# Part 1: Feature list

A feature is one fact about an invoice that a model uses to make a prediction. Each row in the prepared data is one invoice, with nine features. The answer to predict is whether the invoice is an exception.

| # | Feature | Business question | How it is built | If blank | Recommendation |
|---|---|---|---|---|---|
| 1 | **Price variance %** | Are we charged more than we agreed? | Invoice price against PO price | Never | **Keep.** One of two that decide the result |
| 2 | **Quantity variance** | Are we billed for goods we have not received? | Billed to date minus received to date on the PO | Never | **Keep.** The other deciding feature |
| 3 | **Days from PO to invoice** | Did the bill arrive unusually early or late? | Invoice date minus PO date | Never | Optional: no measured gain |
| 4 | **Days from receipt to invoice** | How long after the latest delivery were we billed? | Invoice date minus latest receipt date | Nothing received yet (136 invoices) | Optional: no measured gain |
| 5 | **Supplier size** | Do results differ by supplier size? | 1 small, 2 medium, 3 large | Never | **Use for fairness checks,** not for scoring |
| 6 | **Supplier's past exception rate** | Does this supplier often cause holds? | Share of earlier invoices already held by the invoice date | No earlier invoices (113 invoices) | **Use with care.** Points to small suppliers (see Fairness) |
| 7 | **Supplier's past invoice count** | How far can we trust that rate? | Number of earlier invoices | Never; 0 means no history | Show beside feature 6, for clerks |
| 8 | **Invoice amount** | How much money is at stake? | From the invoice | Never | Use to rank work: no measured gain in accuracy |
| 9 | **Possible duplicate** | Are we about to pay twice? | Same supplier and amount within 60 days, and the PO is billed beyond the order | Never | **Keep as a separate control.** Finds 38 of 40 duplicates, with 2 false alarms |

All counts are **[Practice data]**. Price and quantity variance alone found all 159 exceptions in a separate check on later training invoices, so the other seven added nothing to the score.

Definitions and code are in `notebooks/05_prepare.py`. Oracle sources and owners are in the [Data Inventory](03-data-inventory-and-labeling-plan.md#sources).

## Business review with the AP team

**The last column is the project team's guess [Judgment]. AP has not reviewed this list yet.** The AP Manager should confirm or change each answer before sign-off.

Source systems are typical for Oracle E-Business Suite **[Judgment]**. Confirm them with the Oracle Lead.

| Feature | Plain-English meaning | Source system | Would the AP team agree this matters? |
|---|---|---|---|
| **Price variance %** | How far the invoice price is above or below the PO price | Oracle Payables and Purchasing | **Yes** |
| **Quantity variance** | Units billed so far that we have not received | Oracle Payables and Receiving | **Yes** |
| **Possible duplicate** | This looks like a bill we already have, and the PO is now over-billed | Oracle Payables and Purchasing | **Yes** |
| **Invoice amount** | How much money is at stake | Oracle Payables | **Yes**, for deciding what to work first |
| **Supplier's past invoice count** | How many earlier invoices the supplier's record is based on | Oracle Payables | **Yes**, beside the past exception rate |
| **Supplier's past exception rate** | How often this supplier's earlier invoices went on hold | Oracle Payables (invoices and holds) | **Ask** |
| **Days from PO to invoice** | How long after we ordered the bill arrived | Oracle Purchasing and Payables | **Ask** |
| **Days from receipt to invoice** | How long after the latest delivery the bill arrived. Blank means nothing has arrived | Oracle Receiving and Payables | **Ask** |
| **Supplier size** | Small, medium or large | Supplier master (confirm that Oracle holds it) | **No.** Size is not a reason to hold an invoice. Used only to check fairness |

**Questions for AP on the "Ask" rows**

1. **Past exception rate:** when a supplier is often on hold, is it usually the supplier's fault, or our late receiving or wrong PO prices?
2. **Days from PO to invoice:** does a very early or very late bill make you look twice? How many days is "too early"?
3. **Days from receipt to invoice:** does a long gap mean anything, or do some suppliers simply bill at month-end?
4. **All rows:** what do you check on a suspicious invoice that is not on this list?

**Agreeing that a feature matters is not proof that it helps a model.** Of the five "Yes" rows, only price variance and quantity variance improved the score **[Practice data]**. The others help people decide what to do.

## Left out on purpose

| Field | Reason |
|---|---|
| Exception cause, release reason, release date, action recorded | Known only after someone has worked the invoice. Using them gives the model the answer |
| Receipts and holds dated after the invoice | Not known on the day |
| Invoice, PO and supplier numbers, invoice date | Kept for tracing a row back to Oracle, never used for learning |
| Supplier names, bank accounts, tax IDs, clerk names, free-text notes | Not needed, and may be personal or confidential data |

**What happens if one slips in:** we added the exception cause on purpose. The test score rose to a perfect 100%. With that field blank, as it would be on the day, the same model missed all 175 exceptions **[Practice data]**.

## Wanted but not available

| Feature | Why it matters | Needs | Owner |
|---|---|---|---|
| Days until the discount expires | Shows which hold costs money first | Payment terms | Finance Controller |
| Whether the goods have shipped | The fact most likely to show whether a hold will clear **[Judgment]** | Shipping notices or a dock log | Receiving Manager |
| Delivery or packing slip number on the invoice | Would expose a resent bill that looks like a normal part-delivery | Invoice capture | AP Manager |

---

# Part 2: Readiness gate

| Check | Practice data | Evidence | Real data |
|---|---|---|---|
| Every input was known on the day | Green | Rates recalculated for all 5,000 invoices with no mismatches. Later receipts and holds are excluded | Yellow: use the date AP entered the invoice, not the date printed on it |
| The answer is not hidden in the inputs | Green | Shuffling the answers changed none of the nine features | Repeat the test |
| The pipeline is repeatable | Green | Repeat runs give identical files. The run stops on missing matches or unexpected blanks | Red: needs a scheduled Oracle extract |
| The test is fair | Yellow | Learned from 3,946 older invoices and tested on 1,000 later ones, with no shared POs. That test has now been used | A new test needs newer invoices |
| Suppliers are treated fairly | Yellow | See Fairness below | Red: not tested |
| Personal data is controlled | Not applicable: there is none | Synthetic data | Red: needs Data Protection Officer approval before any extract |
| **The model beats the free alternative** | **Red** | Ties with the match rules | Unknown |

**Overall: the preparation method passes, but the case for a model does not.** Technical readiness is not a reason to spend.

## Fairness

- **The model's flags follow real problems.** It flagged 21% of small suppliers' invoices, where 21% were real exceptions, and 15% for large suppliers, where 15% were real **[Practice data]**.
- **Past exception rate alone would not.** Of the 20 suppliers with the highest rate, 19 were small. Small suppliers have few invoices, so their rates swing by chance, and some holds may come from our own late receiving **[Practice data]**.
- **Control:** report flags and mistakes by supplier size at every gate. Never rank suppliers on the rate without the invoice count beside it.

## What the three mistakes tell us

All three came from one resent bill for $682.48 on a PO delivered in three equal parts. The duplicate looked like the second delivery, so it passed, and the supplier's two genuine invoices were then flagged **[Practice data]**.

**The match rules made the same mistakes, so this needs a better control, not a model:** check each invoice against a specific delivery, such as its packing slip number. **Owner:** AP Manager.

## Limits of this evidence

- **The scores flatter both the model and the rules.** The practice data was built around the same price, quantity and duplicate problems the rules look for.
- **Real invoices are messier.** Freight, tax, wrong units and invoices with no PO are not in this data **[Judgment]**.
- **Dates are too clean.** Every hold here falls on the invoice date. In Oracle, holds can come days later. When we delayed some holds to imitate this, an earlier version of the script got about 1 in 10 supplier rates wrong. The current version got none wrong **[Practice data]**.

## Conditions to reopen

Either job can reopen on its own.

| Job | Reopen if | Owner |
|---|---|---|
| **Find** exceptions | The match rules, run on a month of real invoices, miss enough money to cover the cost of a model | AP Manager |
| **Predict** which holds clear | The conditions in the [Phase II gate](03-phase-2-data-feasibility.md#conditions-to-reopen-the-model-case) are met, including at least $27,000 a year of recoverable discounts, **and** a new fact such as shipping status is available on the hold day | Finance Controller, Receiving Manager |

If either reopens, complete these before training on real data:

1. **Data Protection Officer approves** the fields in the extract. **Owner:** Project Manager.
2. **A scheduled extract ties to Oracle's invoice register** for the same dates. **Owner:** Oracle Lead.
3. **The extract includes the invoice entry and validation dates,** plus 12 extra months of history for supplier rates. **Owner:** Oracle Lead.
4. **The checks in Part 2 are repeated** on the real extract, including the shuffle test. **Owner:** Data Analyst.
5. **The pass mark is agreed before the test is run,** measured against the match rules or the discount-date sort, not against doing nothing. **Owner:** Executive Sponsor.

## Expected concerns

| Stakeholder | Likely concern | Response |
|---|---|---|
| Executive Sponsor | "99.7% is excellent. Why stop?" | The rules already score 99.7% at no extra cost. Calling every invoice clean scores 82.5% and finds nothing |
| Finance Controller | "What did this phase give us?" | A tested pipeline, a specific gap in the duplicate check, and a reason not to spend $50,000 **[Estimate]** |
| AP Manager | "Will this score my suppliers or my clerks?" | No. It scores invoices. Clerk names are left out, and supplier rates are never shown without their count |

## Sponsor decision

- [ ] **Do not fund the model build, and accept the feature list for any future real-data test (recommended)**
- [ ] Fund a Phase IV build now
- [ ] Other

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |
| Receiving Manager | | | |
| Oracle Lead | | | |
| Data Protection Officer | | | |
