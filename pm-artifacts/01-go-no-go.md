# Go/No-Go

**No-go** on building the AI hold-triage model. Fix the receiving, pricing and logging problems first.

This follows the [Phase I conditional go](phase-1-go-no-go.md) and applies its stop tests. The company is fictional.

**How to read the labels**

- **[Estimate]**: an assumption, not measured. Confirm with the named owner before relying on it.
- **[Practice data]**: counted from our 903 synthetic holds. It tests the method and proves nothing about a real company.
- **[Judgment]**: a typical ERP pattern, to be confirmed with the people who do the work.

## Problem statement

Accounts Payable (AP) gets about 1,000 invoice holds a month **[Estimate]** and works them oldest first. Some clear without help once a late receipt is posted. Others need a buyer, a receiver or the supplier to act. AP cannot tell which is which on the day of the hold, so urgent holds wait behind ones that need no work.

## Who is affected

All **[Judgment]**.

| Group | Effect |
|---|---|
| AP team | Chases holds by phone and email, often without logging it |
| Buyers | Interrupted to explain or correct PO prices |
| Receiving | Asked to find and post late receipts |
| Suppliers | Paid late, then call AP for status |
| Finance Controller | Misses early-payment discounts and has less certain accruals at month-end |

## Current pain (estimate)

| Item | Amount | Basis | Confirm with |
|---|---|---|---|
| Holds someone chases | About 650 a month | **[Estimate]** 400 with a recorded action, plus 41% of the 600 without one. The 41% is **[Practice data]** | AP Manager |
| Staff time | About 160 hours a month | **[Estimate]** 15 minutes a hold | AP Manager |
| Staff cost | About $88,000 a year | **[Estimate]** $45 an hour. This is capacity, not cash | Finance Controller |
| Recoverable discounts | About $36,000 a year | **[Estimate]** 30 a month at $100 each | Finance Controller |

## Business feasibility

**Yellow: real problem, but the return rests on one untested estimate.**

- **No staff time is counted.** The model finds holds that clear without help, so there is no chasing to save. Phase I counted $40,500 a year for this, which overstated the return.
- **Only early-payment discounts are left:** $36,000 a year, less $15,000 running cost, is $21,000 a year **[Estimate]**.
- **Payback on the $60,000 cost is about 2.9 years at best.** If only half the discounts are recovered, the net is $3,000 a year and payback is 20 years **[Estimate]**.

## Data feasibility

**Red: one stop test failed.** All results are **[Practice data]**.

| Check | Result | Limit | Outcome |
|---|---|---|---|
| "No action" holds that were really chased, in a 30-hold review | 14 | Stop at 10 | **Fail** |
| Releases with reason "Other" | 41% | Stop above 50% | Pass, narrowly |
| Hold history | Over 13 months | At least 12 | Pass |

A smaller scope did not rescue it. For quantity holds alone, the logging was more reliable, but the best group we found cleared 77% of the time against a 95% target. That was a simple test of pairs of clues, not a full model.

## Implementation feasibility

**Yellow: buildable, but not ready.** All **[Judgment]**.

- The tools are standard and the first version is small.
- A support owner, a daily Oracle extract and security access are not yet confirmed.
- AP would have to trust a list that says "leave this one alone".

## Decision (go / no-go / go with conditions)

**No-go.** Do not release the $50,000 build budget **[Estimate]**.

**Do instead, without AI.** Dates are proposals, counted from sponsor sign-off.

| Action | Why | Owner | Due |
|---|---|---|---|
| **First:** payment terms check. From Oracle, report how many held invoices a month have early-payment discount terms, and the average discount | Shows whether the 300 pass mark in Open risks can be reached at all. It needs 30% of about 1,000 holds a month to lose a discount **[Estimate]**, and many suppliers may not offer one **[Judgment]** | Finance Controller | Week 1 |
| Dock check: for 30 late receipts, compare the packing slip or dock log date with the posting date | Shows whether goods sat unposted or had not arrived. Oracle's posting date alone cannot tell us **[Judgment]** | Receiving Manager | Week 2 |
| Post receipts on the day goods arrive, if the dock check shows late posting | Could remove at most 22% of all holds (201 of 903), and possibly far fewer **[Practice data]** | Receiving Manager | Week 4 |
| Correct PO prices at source. Keep the 2% tolerance and test passing anything up to $50 over the PO price, with Finance approval | Price holds are 53% of the total. The $50 limit would remove 15% of them (69 of 475) and let $1,729 through unreviewed. A 5% tolerance would remove 16% but let $40,402 through **[Practice data]** | Procurement Manager | Week 6 |
| Log every chase and limit the use of "Other" | Fixes the failed stop test | AP Manager | Week 2 |

**Reconsider after three months of clean logging, if all of these are true:**

1. Fewer than 10 of 30 "no action" holds turn out to have been chased.
2. Enough holds remain to justify the cost.
3. A test on later holds reaches 95%, using only facts known on the hold day.
4. Finance accepts the payback.

## Challenge and response

Five challenges to using AI here, each with the best honest reply. Two are answered. Three are not, and are carried into Open risks.

| # | Challenge | Response | Status |
|---|---|---|---|
| 1 | It saves time on holds nobody chases | Agreed, so staff time is no longer counted. The value would come from reaching urgent holds sooner and keeping discounts, but we have no evidence that queue order is why discounts are lost | **Open** |
| 2 | It sorts the queue instead of shrinking it | True, so the process fixes come first. A queue will remain: same-day posting and the $50 limit together remove at most 30% of holds (270 of 903) **[Practice data]**. Correcting PO prices at source would remove more, but we have not measured it | Answered |
| 3 | The history teaches it the wrong lesson | Do not train on the old history. Log every chase for three months, then repeat the 30-hold review. Fewer than 10 chased is the pass mark | Answered, if AP keeps up the logging |
| 4 | The deciding facts are not in the system on the hold day | We cannot show otherwise. The best group cleared 77% of the time (17 of 22 later holds) against a 95% target **[Practice data]**. Shipping notices or a dock log might help, but neither has been tested | **Open** |
| 5 | Simple rules do the useful part, and an auditor can follow them | The audit concern is manageable, because the model would only advise and people would still release holds. We have no evidence that a model beats the rules | **Open** |

## Open risks

| Risk | Response | Owner |
|---|---|---|
| Challenge 1: working urgent holds sooner may not recover any discounts | First run the payment terms check. If fewer than 300 held invoices a month have discount terms, at about $100 each, the pass mark cannot be reached: stop there. If the average discount differs, reset the pass mark first (at $300 it would be 100). Otherwise, count the discounts lost each month today, with holds worked oldest first. **Pass mark: at least 300.** Below 125, the model costs more to run than it recovers. Both credit the model only with what a free sort by discount date would not save: 1 in 10 lost discounts, at $100 each **[Estimate]**. Then review 30 lost discounts to check the 1 in 10, and reset the pass mark if it differs | Finance Controller |
| Challenge 4: hold-day data may never be good enough to reach 95% | Use the dock check to see which arrival facts exist, ask the top suppliers about shipping notices, then retest | Receiving Manager |
| Challenge 5: simple rules may do as well as a model | Run due-date order, a duplicate check and a three-day escalation first. Any model must beat that result on the same holds | AP Manager |
| The decision rests on synthetic data, and real holds may behave differently | Repeat the 30-hold review on real holds before treating this as final | AP Manager |
| The process fixes stall and the pain continues | Report hold volume and age to the sponsor monthly | Executive Sponsor |
| AP sees logging as extra work and skips it | Keep it to one short list of codes, with a monthly spot check | AP Manager |
| A looser price tolerance lets overcharges through | Finance approves any change, with a dollar cap | Finance Controller |
| Duplicate invoices get paid: they caused about 4% of holds, and one passed the match **[Practice data]** | Keep the duplicate check separate from this project | AP Manager |
