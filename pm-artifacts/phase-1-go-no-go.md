# Phase I Go/No-Go: Invoice Exception Triage

**Methodology:** CPMAI Phase I, Business Understanding
**Date:** 2026-12-07
**Status:** Draft for sponsor decision

> **Practice case.** The company is fictional. All volumes, costs and ratings are illustrative assumptions, not measured results.

## Decision requested

**Conditional go.** Approve $10,000 and four weeks for Phase II (Data Understanding) only. Hold the remaining $50,000 of the build budget until the data passes the stop tests below.

The problem is clear and the scope is small. However, we have not yet shown that Oracle's hold history tells us what we need to know, and the cash return is modest.

## The problem

Accounts Payable (AP) receives about 1,000 invoice holds a month and works them oldest first. About 600 are released with no recorded action, often after a late receipt is posted. Staff spend time on holds that may not need it, while urgent ones wait.

**Proposed solution:** a daily list that predicts which holds will clear within three days without help, so AP can work the others first.

| In scope | Out of scope |
|---|---|
| Ranking 3-way match holds (PO, receipt, invoice) | Changing the match, which stays a rule in Oracle |
| Predictive analytics, one CPMAI pattern | Anomaly detection, supplier emails and agents |
| Advice to AP staff | Releasing holds or paying invoices automatically |

**Try first, without AI:** review whether match tolerances are too tight and whether receipts are posted late. If those fixes remove most holds, this project may not be needed.

## Business case (illustrative)

| Item | Calculation | Per year |
|---|---|---|
| Staff time freed | 300 holds a month x 15 minutes x $45 an hour | $40,500 |
| Early-payment discounts recovered | 30 more a month x $100 each | $36,000 |
| **Total benefit** | | **$76,500** |
| Running cost | Support and monitoring | -$15,000 |
| **Net benefit** | | **$61,500** |

**One-time cost:** $60,000, including Phase II.

| View | Net benefit per year | Payback |
|---|---|---|
| Full benefit | $61,500 | About 1 year |
| Half the benefit | $23,250 | About 2.6 years |
| Cash only (discounts, no staff time) | $21,000 | About 2.9 years |

Freed staff time is capacity, not cash, unless it reduces overtime, temporary staff or hiring.

## Feasibility checks

Green means go. Yellow means go only with an owner, an action and a date. Red means stop or reduce scope. Weeks are counted from approval.

| Check | Rating | Why | Action | Owner | Due |
|---|---|---|---|---|---|
| **Business** | | | | | |
| Clear problem | Green | One decision: which holds to work first | None | | |
| Willingness to change | Yellow | AP is used to working oldest first | Agree a pilot with two AP analysts | AP Manager | Week 2 |
| Enough return | Yellow | Payback depends on how freed time is used | Confirm cost figures and the use of freed time | Finance Controller | Week 3 |
| **Data** | | | | | |
| Measures what matters | Yellow | Oracle may not record calls and emails that cleared a hold | Review 30 "no action" releases with AP | AP Manager | Week 2 |
| Enough of it | Green | About 12,000 holds a year | Confirm in the first extract | | |
| Good enough quality | Yellow | Release reasons and receipt dates are untested | Profile 12 months of holds | Data Analyst | Week 4 |
| **Implementation** | | | | | |
| Technology and skills | Yellow | Standard tools, but no support owner yet | Name a support owner | IT Manager | Week 4 |
| Time to deliver | Green | Small first version: 4 weeks of data work, then 8 to build | Avoid quarter-end | | |
| Usable where needed | Yellow | Daily extract and security access not confirmed | Confirm access and where AP will see the list | Oracle Lead | Week 3 |

## Stop tests at week 4

Stop, or return with a smaller scope, if **any** of these is true:

1. In the 30-hold review, 10 or more "no action" releases were actually chased by someone.
2. More than half of releases carry the reason "Other", and no other data shows why they cleared.
3. Less than 12 months of usable hold history is available.
4. Tolerance or receiving fixes would remove most of the holds.
5. Finance cannot support a payback the sponsor accepts.

## What success looks like

| Measure | Today | Target |
|---|---|---|
| Holds on the "can wait" list that clear within three days | 60% if every hold were left to wait | At least 95% |
| Share of self-clearing holds the list finds | None | At least 50% (about 300 a month) |
| Holds released by the model | None | None |

At these targets, about 16 holds a month would be told to wait when they needed action.

## Main risks and controls

| Risk | Control |
|---|---|
| A hold is told to wait, then is paid late | Any hold still open after three days returns to the work list. Invoices near their due or discount date never go on the "can wait" list |
| The model learns from hidden staff effort | 30-hold review before any build |
| Staff treat the score as approval to pay | Only authorized people release holds, under existing segregation of duties |
| Accuracy drops as suppliers or processes change | Monthly accuracy check, with a return to oldest first if it falls below target |

## Sponsor decision

- [ ] Go: fund the full project
- [ ] **Conditional go: fund Phase II only (recommended)**
- [ ] No-go

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |
