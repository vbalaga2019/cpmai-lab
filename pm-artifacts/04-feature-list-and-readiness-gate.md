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

1. **Real project: go back to Phase II. Do not go to modeling.** Keep the $50,000 build budget **[Estimate]** unspent. The [loop-back plan](#loop-back-plan) says what must be true to return, and when to stop for good.
2. **Accept the feature list below** as the starting specification for a real extract.

**Already decided by the Project Manager: go for practice modeling,** on synthetic data only, to learn the Phase IV method. It uses none of the build budget, and its scores are not evidence for funding. See [Practice modeling](#practice-modeling-go-with-conditions).

**Why the real project goes back:** the data is not ready. Labels for the hold prediction do not exist yet, some quality issues are still open, and nothing has been tested on real invoices. Where the practice data was good enough to try a small model, it added nothing to the match rules AP already has.

| Job for AI | Best result on later invoices or holds | What it had to beat | Verdict |
|---|---|---|---|
| **Find** exceptions | 99.7% accurate, 1 of 175 exceptions missed **[Practice data]** | Match rules: also 99.7%, with the same three mistakes **[Practice data]** | No gain |
| **Predict** which quantity-received holds clear within three days without a chase | Best group: 17 of 25 (68%) **[Practice data]** | 95% target | Far short |

The second result compares simple groups of holds. No full model was trained for that job.

---

# Part 1: Feature list

A feature is one fact about an invoice that a model uses to make a prediction. Each row in the prepared data is one invoice, with ten features. The answer to predict is whether the invoice is an exception.

| # | Feature | Business question | How it is built | If blank | Recommendation |
|---|---|---|---|---|---|
| 1 | **Price variance %** | Are we charged more than we agreed? | Invoice price against PO price | Never | **Keep.** One of two that decide the result |
| 2 | **Quantity variance** | Are we billed for goods we have not received? | Billed to date minus received to date on the PO | Never | **Keep.** The other deciding feature |
| 3 | **Days from PO to invoice** | Did the bill arrive unusually early or late? | Invoice date minus PO date | Never | Optional: no measured gain |
| 4 | **Days from receipt to invoice** | How long after the latest delivery were we billed? | Invoice date minus latest receipt date | Nothing received yet (136 invoices) | Optional: no measured gain |
| 5 | **Supplier size** | Do results differ by supplier size? | 1 small, 2 medium, 3 large | Never | **Use for fairness checks,** not for scoring |
| 6 | **Supplier's past exception rate** | Does this supplier often cause holds? | Share of earlier invoices already held by the invoice date | No earlier invoices (113 invoices) | **Do not use for scoring** until holds are split by cause (Challenge 2). Points to small suppliers (see Fairness) |
| 7 | **Supplier's past invoice count** | How far can we trust that rate? | Number of earlier invoices | Never; 0 means no history | Show beside feature 6, for clerks |
| 8 | **Invoice amount** | How much money is at stake? | From the invoice | Never | Use to rank work: no measured gain in accuracy |
| 9 | **Possible duplicate** | Are we about to pay twice? | Same supplier and amount within 60 days with the PO billed beyond the order, or same supplier and same invoice number digits | Never | **Keep as a separate control** (Challenge 3). Finds 39 of 40 duplicates, with 2 false alarms |
| 10 | **Price variance in dollars** | What does the price gap cost us? | Price difference x quantity | Never | **Use to rank work** (Challenge 1). Added after the role-play challenge, so not in the scores below |

All counts are **[Practice data]**. Price and quantity variance alone found all 159 exceptions in a separate check on later training invoices, so the other seven features tested added nothing to the score.

Definitions and code are in `notebooks/05_prepare.py`. Oracle sources and owners are in the [Data Inventory](03-data-inventory-and-labeling-plan.md#sources).

## Business review with the AP team

**The last column is the project team's guess [Judgment]. AP has not reviewed this list yet.** The AP Manager should confirm or change each answer before sign-off.

Source systems are typical for Oracle E-Business Suite **[Judgment]**. Confirm them with the Oracle Lead.

| Feature | Plain-English meaning | Source system | Would the AP team agree this matters? |
|---|---|---|---|
| **Price variance %** | How far the invoice price is above or below the PO price | Oracle Payables and Purchasing | **Yes** |
| **Quantity variance** | Units billed so far that we have not received | Oracle Payables and Receiving | **Yes** |
| **Price variance in dollars** | What the price gap costs us on this invoice | Oracle Payables and Purchasing | **Yes**, for deciding what to work first |
| **Possible duplicate** | This looks like a bill we already have: same amount on an over-billed PO, or the same invoice number | Oracle Payables and Purchasing | **Yes** |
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

**Agreeing that a feature matters is not proof that it helps a model.** Of the six "Yes" rows, only price variance % and quantity variance are known to improve the score **[Practice data]**. The others help people decide what to do.

## Challenges from an AP manager

> **This is a role-play by the project team, not feedback from a real AP manager.** We tested each challenge on the practice data. The real AP Manager should still review the list.

### Challenge 1: price variance %

**"A percentage doesn't tell me what it costs. You'll have my clerks chasing pennies while real money walks past."**

**Fair.** All figures **[Practice data]**:

- Invoice I04926 is held for being 4.8% over the PO. The overcharge is **$1.68**.
- Invoice I02423 passes at 0.9% over. The overcharge is **$2,172.50**.
- The largest 10% of price holds (48 of 475) carry 58% of the overcharge.
- Overcharges inside the 2% tolerance add up to $53,227 on 857 invoices.

**Change:** keep the percentage, because it matches the tolerance rule. **Add the overcharge in dollars** (price difference x quantity) to rank the work. Report the total passed inside the tolerance each month, so Finance can see what the tolerance costs.

**Proposal: add a dollar limit to the 2% tolerance.** These invoices are within 2% of the PO, so they pass on price today. All figures **[Practice data]**:

| Hold if the overcharge is more than | Extra invoices held | Overcharges AP would review | Increase in all holds |
|---|---|---|---|
| $50 | 208 | $41,964 | 23% |
| $100 | 126 | $36,128 | 14% |
| **$250 (proposed starting point)** | **46** | **$24,193** | **5%** |
| $500 | 14 | $12,423 | 2% |

**Pair it with the $50 pass** already proposed in the [Go/No-Go](01-go-no-go.md). Passing price holds of $50 or less would release 69 holds and let $1,729 through. With both limits, AP has 23 fewer holds (46 added, 69 released).

- **Approval:** the Finance Controller approves both limits and reviews them after three months.
- **This is money to review, not savings.** Some differences will be valid, and some will come from an outdated PO price **[Judgment]**.
- **Control:** suppliers can learn a limit and stay just under it. Procurement reviews a monthly report of overcharges passed, by supplier, and Internal Audit tests the control.
- **Before choosing an amount,** rerun this table on real invoices.

### Challenge 2: supplier's past exception rate

**"You're marking suppliers down for our own mistakes. If Receiving posts late, that isn't the supplier's fault."**

**Fair.** More than half of small suppliers' holds (204 of 353) are quantity-received holds. Posting receipts on the day goods arrive could remove up to 201 of the 386 such holds across all suppliers **[Practice data]**. Price holds have the same problem when our PO price is out of date **[Judgment]**.

**Change:** **do not use the rate to score invoices or rank suppliers.** Replace it with separate rates for price holds and quantity holds, and count a hold against a supplier only when AP records the supplier as the cause. That needs a new "who caused it" code, logged with each chase. This costs no accuracy, because the feature added nothing to the score.

### Challenge 3: possible duplicate

**"Your flag points at the wrong invoice. I'd hold the real bill and pay the copy."**

**Fair, and the most serious of the three.** The flag missed 2 of 40 duplicates. Both were on POs delivered in three equal parts, and both times it flagged the supplier's **next genuine delivery** instead **[Practice data]**:

| PO | Duplicate that passed the flag | Genuine delivery flagged instead |
|---|---|---|
| PO103491 | I04476, $682.48 | I04725 |
| PO103323 | I04532, $2,115.82 | I04571 |

The match rules held I04532 for another reason (billed for more than received). I04476 was not held at all.

**Change:**

1. **Add an invoice number check:** same supplier and same digits, ignoring prefixes. I04532 is "INV-65829", a copy of "65829". With this check the flag finds **39 of 40**, with no new false alarms **[Practice data]**. **Done.**
2. **Show every invoice on the PO with the same amount,** not only the latest, so the clerk can pick out the copy.
3. **Compare packing slip numbers** to catch the last one. I04476 has a new invoice number, so only a delivery-level check can find it. Needs a field we do not have.

### Result

| Feature | Before | After | Owner | Status |
|---|---|---|---|---|
| Price variance % | Keep | Keep, and add the overcharge in dollars | Data Analyst | Done in the pipeline |
| Supplier's past exception rate | Use with care | Not for scoring. Split by cause once causes are logged | AP Manager | Open: due with chase logging, week 6. Until then the rate stays in the data but should not be used for scoring |
| Possible duplicate | Keep | Keep, and add the invoice number check | Data Analyst | Done in the pipeline |

None of these changes the gate decision.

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

## Gate decision

| Scope | Decision | Decided by |
|---|---|---|
| **Real project** and its $50,000 build **[Estimate]** | **Go back to Phase II** | Recommended. Awaiting the Executive Sponsor |
| **Practice modeling** on synthetic data | **Go, with conditions** | Project Manager, 2026-12-11 |

### Real project: go back to Phase II

CPMAI expects a project to loop back when the data is not ready. This is a normal result of the gate, not a failure.

| Gate question | Find exceptions | Predict which holds clear | Status |
|---|---|---|---|
| **1. Quality issues fixed or accepted?** | No: two issues are still open, and four acceptances need a signature | No: the same | **Not met** |
| **2. Labels available?** | Practice data: yes. Real data: no | No. "Was it chased?" was never recorded, and the stand-in label is wrong on 1 in 4 holds it calls "cleared alone" (87 of 336) **[Practice data]** | **Not met** |
| **3. Leakage checked?** | Yes, for all ten features | Partly: inputs are limited to hold-day facts, but there is no final feature set to test | **Met on practice data.** Repeat on real data |
| **4. Personal data handled?** | The practice data has none. Fields to leave out are listed in Part 1 | Same. Chase logs also show which clerk did what | **Not met for real data:** the Data Protection Officer has not approved an extract |
| **Decision** | **Go back** | **Go back** | **Go back to Phase II** |

### Quality issues: fixed, accepted or open

| Issue | Finding | Status | Who decides |
|---|---|---|---|
| Nothing received by the invoice date | 136 invoices **[Practice data]** | **Proposed: accept.** Left blank, because it is a real warning sign | AP Manager |
| New supplier with no history | 113 invoices **[Practice data]** | **Proposed: accept.** Left blank, with the invoice count beside it | AP Manager |
| Release reason "Other" | 41% of holds **[Practice data]** | **Proposed: accept for features,** because the field is not used. Still needs fixing for labels | AP Manager |
| Duplicate invoices | The flag finds 39 of 40 **[Practice data]** | **Proposed: accept** the one miss for practice. It needs a delivery-level check | AP Manager |
| Bad values in the raw data | An earlier version let 37 planted errors through: 10 negative amounts, 15 invoices dated before the PO, 3 future dates, 3 impossible prices and 6 wrong totals **[Practice data]** | **Fixed.** The pipeline now stops and lists them, and clean data still passes | Data Analyst |
| **Goods never received** | 8 of the 136 invoices, worth $24,864 **[Practice data]** | **Open.** Confirm each supplier credit | Finance Controller |
| **Unit of measure** | Cannot be tested: the field is missing | **Open.** Add it to the extract | Oracle Lead |

### Practice modeling: go, with conditions

The four gate questions are met for practice only: known quality gaps are accepted below, the labels exist for finding exceptions, leakage is checked, and there is no personal data.

**Gaps accepted by the Project Manager on 2026-12-11, for practice only**

| # | Gap | What it means for the results |
|---|---|---|
| 1 | Units of measure cannot be tested | Errors such as boxes billed as eaches will not show up |
| 2 | 8 invoices, worth $24,864, have no goods receipt **[Practice data]** | They stay in the data as exceptions |
| 3 | One duplicate, I04476, cannot be caught with the fields we have | Any model that catches it should be checked for leakage |
| 4 | The practice data was built around the match rules | Scores will look better than they would on real invoices |

**Conditions**

1. **Synthetic data only.** No real extract until the loop-back plan allows it.
2. **Exception finding only.** The hold prediction has no reliable labels.
3. **Compare every model with the match rules,** not only with doing nothing.
4. **Choose models on training data.** The later-date test has already been used, so a new final score needs newly generated invoices.
5. **Do not use practice scores to ask for funding.**

These acceptances do not carry over. The real project must close or accept each gap again, with the owners named above.

### Loop-back plan

Weeks and months count from sponsor sign-off, as in the [Data Inventory and Labeling Plan](03-data-inventory-and-labeling-plan.md). None of this uses the build budget.

| # | Phase II work to finish | Owner | Due | Done when |
|---|---|---|---|---|
| 1 | Payment terms report | Finance Controller | Week 1 | It shows at least $27,000 a year of recoverable discounts. **If not, stop the hold prediction for good** |
| 2 | Run the quality scorecard on the first real extract. It finds what the pipeline does not, such as look-alike suppliers | Data Analyst | With item 4 | Every failed check is fixed at the source or accepted in writing |
| 3 | Privacy approval for the extract and chase logs | Data Protection Officer | Before the first real extract | Approved field list, in writing |
| 4 | First real extract, including unit of measure and entry dates | Oracle Lead | To be agreed | It ties to Oracle's invoice register |
| 5 | Run the match rules on one month of real invoices | AP Manager | After item 4 | The value of missed exceptions is known. **If it is less than a model would cost, stop exception finding for good** |
| 6 | Log every chase | AP Manager | Week 6 to about month 14 | 12 months of labels that pass the monthly checks |
| 7 | Find out whether shipping status can be known on the hold day | Receiving Manager | To be agreed | A yes or no, with the source named |

**Return to this gate** after items 1 to 5 for exception finding, and after all seven for the hold prediction. Items 1 and 5 can end the case early and cheaply, so do them as soon as possible.

## Supporting checks

| Check | Practice data | Evidence | Real data |
|---|---|---|---|
| Every input was known on the day | Green | Rates recalculated for all 5,000 invoices with no mismatches. Later receipts and holds are excluded | Yellow: use the date AP entered the invoice, not the date printed on it |
| The answer is not hidden in the inputs | Green | Shuffling the answers changed none of the ten features | Repeat the test |
| The pipeline is repeatable and safe | Green | Repeat runs give identical files. The run stops on missing matches, unexpected blanks and impossible values | Red: needs a scheduled Oracle extract |
| The test is fair | Yellow | Learned from 3,946 older invoices and tested on 1,000 later ones, with no shared POs. That test has now been used | A new test needs newer invoices |
| Suppliers are treated fairly | Yellow | See Fairness below | Red: not tested |
| Personal data is controlled | Not applicable: there is none | Synthetic data | Red: needs Data Protection Officer approval before any extract |
| **The model beats the free alternative** | **Red** | Ties with the match rules | Unknown |

**Overall: the preparation method works on practice data, so practice modeling can go ahead. For the real project, the data is not ready and the case for a model is not made.**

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

## Before training on real data

Once the loop-back plan is complete:

1. **Repeat the supporting checks** on the real extract, including the shuffle test. **Owner:** Data Analyst.
2. **Include the invoice entry and validation dates,** plus 12 extra months of history for supplier rates. **Owner:** Oracle Lead.
3. **Agree the pass mark before the test is run,** measured against the match rules or the discount-date sort, not against doing nothing. **Owner:** Executive Sponsor.

The [Phase II gate](03-phase-2-data-feasibility.md#conditions-to-reopen-the-model-case) conditions still apply to the hold prediction.

## Expected concerns

| Stakeholder | Likely concern | Response |
|---|---|---|
| Executive Sponsor | "Are we going backward?" | We are finishing work that modeling depends on. Two early checks can end the case before any build money is spent |
| Executive Sponsor | "99.7% is excellent. Why stop?" | The rules already score 99.7% at no extra cost. Calling every invoice clean scores 82.5% and finds nothing |
| Finance Controller | "What did this phase give us?" | A tested pipeline, a specific gap in the duplicate check, and a reason not to spend $50,000 **[Estimate]** |
| AP Manager | "Will this score my suppliers or my clerks?" | No. It scores invoices. Clerk names are left out, and supplier rates are never shown without their count |

## Sponsor decision

For the real project. Practice modeling does not need sponsor approval, because it uses no budget and no real data.

- [ ] **Go back to Phase II, following the loop-back plan (recommended)**
- [ ] Go to Phase IV, modeling, now
- [ ] Stop the project
- [ ] Other

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |
| Receiving Manager | | | |
| Oracle Lead | | | |
| Data Protection Officer | | | |
