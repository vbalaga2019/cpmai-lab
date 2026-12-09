# ROI and Iteration Plan: Invoice Exception Triage

**Status:** Draft for sponsor decision
**Follows:** [Go/No-Go](01-go-no-go.md) (no-go on the build) and the [Baseline](02-baseline.md)

> **Practice case.** The company is fictional and the data is synthetic. Figures test the method and prove nothing about a real company.

**How to read the labels**

- **[Estimate]**: an assumption, not measured. Confirm with the named owner before relying on it.
- **[Practice data]**: counted from our 5,000 synthetic invoices and 903 holds.
- **[Judgment]**: a typical ERP pattern, to be confirmed with the people who do the work.

## Decision requested

**Approve Iterations 0 and 1 below. They spend no AI budget.** Keep the $50,000 build budget **[Estimate]** on hold until Iteration 1 passes its gate.

Process fixes and simple rules return more, sooner and with less risk than a model. The model's only remaining benefit is early-payment discounts, and we have not shown those exist in enough volume.

---

# Part 1: Return on investment

## What exceptions cost today

Annual figures for 60,000 invoices.

| Measure | Value | Basis |
|---|---|---|
| Exception rate | 18.1% | **[Practice data]** |
| Exceptions | About 900 a month | **[Practice data]** rate x 60,000 a year |
| Staff time | $79,238 a year (range $41,086 to $211,302) | **[Estimate]** 65% worked, 15 minutes each, $45 an hour |
| Delay before payment | 6.5 days on average | **[Practice data]** |

Staff time is capacity, not cash, unless it reduces overtime, temporary staff or hiring. The range is wide because minutes per exception are a guess. Timing 30 exceptions would narrow it more than any other step.

## The "no AI" bar

AI is proposed for two different jobs. Each has a free alternative to beat.

| Job | Free alternative | Its result | What AI must do |
|---|---|---|---|
| **Find** exceptions | Three rules: price more than 2% off the PO, more billed than received, and a duplicate check | Caught 899 of 900, wrongly held 4 of 4,100 good invoices **[Practice data]** | Little room to beat this on our data. AI could only help with what rules miss: invoices with no PO, wrong POs, small steady overcharges and fraud **[Judgment]** |
| **Sort** the hold queue | Work holds by discount date, with a three-day escalation | Not yet measured | Save discounts the sort would still lose |

The model in the go/no-go does the second job, so it must beat the sort, not today's oldest-first queue.

## Option A: process fixes, no AI

| Fix | Holds removed | Staff time freed | Cost |
|---|---|---|---|
| Post receipts on the day goods arrive | Up to 201 of 903 (22%) **[Practice data]** | Up to about $17,600 a year **[Estimate]** | Process change in Receiving |
| Pass anything up to $50 over the PO price, keeping the 2% tolerance | 69 of 903 (8%), letting $1,729 through unreviewed **[Practice data]** | About $6,000 a year **[Estimate]** | Finance approval |
| **Both** | **Up to 270 (30%)** | **Up to about $23,700 a year** | **Little or none** |

Staff time assumes removed holds need the same work as the average hold. Same-day posting helps only if the dock check shows receipts are posted late, so its figure is a ceiling.

## Option B: the AI triage model

| Item | Amount | Basis |
|---|---|---|
| Staff time saved | $0 | It finds holds nobody works, so there is no work to save |
| Discounts recovered | $36,000 a year | **[Estimate]** 30 more a month, at $100 each |
| Running cost | -$15,000 a year | **[Estimate]** |
| **Net benefit** | **$21,000 a year** | |
| One-time cost | $60,000 | **[Estimate]** |
| **Payback** | **2.9 years at best** | 20 years if only half the discounts are recovered |

**This rests on one untested number.** The model is credited with saving 1 in 10 lost discounts that a free sort would not **[Estimate]**. To recover 30 a month, AP must lose 300 discounts a month today: a third of all holds. That only works if a third or more of held invoices carry discount terms.

| Held invoices with discount terms | Most the model could add | Net per year | Payback on $60,000 |
|---|---|---|---|
| 10% | 9 a month | -$4,200 | Never |
| 20% | 18 a month | $6,700 | About 9 years |
| 33% or more | 30 a month | $21,000 | 2.9 years |

This assumes every available discount is lost today, at $100 each **[Estimate]**. Many suppliers do not offer discounts **[Judgment]**, so the first row may be the most likely.

## Comparison

| | Option A: process fixes | Option B: AI model |
|---|---|---|
| Benefit | Up to $23,700 a year of capacity | Up to $21,000 a year of cash, if discounts exist |
| One-time cost | Little or none | $60,000 |
| Risk | Overcharges let through, capped by the $50 limit | Holds told to wait that needed action |
| Evidence | **[Practice data]**, needs the dock check | One untested estimate |
| An auditor can follow it | Yes | Harder |

The two can be combined: process fixes first, then the model on whatever queue remains. The fixes would shrink the model's queue and its value.

---

# Part 2: Iteration plan

Each iteration buys an answer to one question, with a pass mark agreed before it starts. A result between the pass and stop marks gets one extension, with a named cause, a budget and an end date. Weeks are counted from sponsor sign-off.

## Iteration 0: check the ceiling and fix the process (weeks 1 to 6, no AI)

**Question:** is there enough value for a model, and how much can process fixes remove?

| Step | Owner | Due | Pass | Stop the AI case |
|---|---|---|---|---|
| Payment terms report: held invoices a month with discount terms, and the average discount | Finance Controller | Week 1 | At least 300 a month at about $100 each, or the same value at a different average | Fewer than 300 at about $100 each |
| Dock check: compare dock date with posting date for 30 late receipts | Receiving Manager | Week 2 | Shows how many receipts were posted late | None. This decides the receiving fix |
| Log every chase, and limit the use of "Other" | AP Manager | Week 2 | Starts on time, with a monthly spot check | None. It feeds Iteration 1 |
| Post receipts on arrival, if the dock check shows late posting | Receiving Manager | Week 4 | Hold volume falls | None |
| Correct PO prices at source, and test the $50 limit with Finance approval | Procurement Manager | Week 6 | Price holds fall | None |

**Gate:** if the payment terms report fails, close the AI case and keep the process fixes.

## Iteration 1: measure the free alternative (months 2 to 4, no AI)

**Question:** after the fixes, what does the free sort leave on the table?

| Step | Owner | Pass | Stop the AI case |
|---|---|---|---|
| Sort the hold queue by discount date, with a three-day escalation | AP Manager | Running by month 2 | None |
| Count discounts still lost each month, with the reason for each | Finance Controller | At least 300 lost, before the sort | Under 125 lost: the model costs more to run than it recovers |
| Review 30 lost discounts: would working holds sooner have saved them? | Finance Controller | At least 1 in 10 | Under 1 in 10 |
| Repeat the 30-hold review of "no action" holds | AP Manager | Fewer than 10 were really chased | 10 or more |
| Report hold volume and age to the sponsor | Executive Sponsor | Monthly | Process fixes stall |

**Gate:** release a capped data budget for Iteration 2 only if every pass mark is met.

## Iteration 2: test the data (about four weeks, only if Iteration 1 passes)

**Question:** using only facts known on the hold day, can we predict which holds will clear?

| Measure | Pass | Stop |
|---|---|---|
| Holds on the "can wait" list that really clear within three days | 95% or more on later holds | Under 85% |
| Self-clearing holds the list finds | 50% or more | Under 25% |
| Compared with a simple rule, for example shipping notices | Beats it by enough to cover its cost | No better than the rule |

If it falls short, find out why before funding more: too few holds, bad labels, missing facts, a weak model or chance. Only a weak model is fixed by more modeling.

**Gate:** release the build budget only if every pass mark is met.

## Iteration 3: pilot (three months, only if Iteration 2 passes)

**Question:** does the list save discounts in daily use?

Two AP analysts use the list. Discount figures are for all holds, scaled to the share the analysts handle.

| Measure | Success | Stop | Owner |
|---|---|---|---|
| Extra discounts saved a month, beyond the sort | 30 or more | Under 13 | Finance Controller |
| Holds on the list that really clear | 95% or more | Under 85% | Data Analyst |
| Analysts follow the list | 80% of the time | Under 50% after coaching | AP Manager |
| Holds released by the model | None | Any: stop that day | Finance Controller |

Success needs every measure. One stop result is enough to end the pilot. The sponsor makes the call, not the team that built the model.

## Open risks

| Risk | Response | Owner |
|---|---|---|
| Two volume figures are in use: 1,000 holds a month in the go/no-go, about 900 here | Agree one figure from the first Oracle extract | Finance Controller |
| The rules were tested only on synthetic data with three causes | Run them on real invoices, including ones with no PO | AP Manager |
| AP stops logging chases | Keep one short list of codes, with a monthly spot check | AP Manager |
| A looser price tolerance lets overcharges through | Finance approves any change, with a dollar cap | Finance Controller |

## Sponsor decision

- [ ] **Approve Iterations 0 and 1 (recommended)**
- [ ] Approve Iterations 0 and 1, and close the AI case now
- [ ] Other

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |
