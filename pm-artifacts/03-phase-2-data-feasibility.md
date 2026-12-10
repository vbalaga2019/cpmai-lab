# Phase II Gate: Data Feasibility for Invoice Exception Triage

**Methodology:** CPMAI Phase II, Data Understanding
**Date:** 2026-12-09
**Status:** Draft for sponsor decision
**Follows:** [Phase I Go/No-Go](phase-1-go-no-go.md) and the [ROI and Iteration Plan](02-roi-and-iteration-plan.md)

> **Practice case.** The company is fictional and the data is synthetic. Figures test the method and prove nothing about a real company.

**How to read the labels**

- **[Practice data]**: counted from our 903 synthetic holds (January 2025 to February 2026).
- **[Estimate]**: an assumption, not measured. Confirm with the named owner before relying on it.
- **[Judgment]**: a typical ERP pattern, to be confirmed with the people who do the work.

## Decision requested

**Close the triage model case. Keep the process fixes and the free sort by discount date.** Keep the $50,000 build budget **[Estimate]** unspent.

**Reopen only if** the week 1 payment terms report shows at least $27,000 a year of recoverable discounts on quantity-received holds. That is the least the model needs to cover its running cost ($15,000) and ongoing label checks (about $12,000) **[Estimate]**. See the [Data Inventory and Labeling Plan](03-data-inventory-and-labeling-plan.md).

## What we tested

Whether Oracle's hold history can support the prediction: *"Will this hold clear within three days without anyone chasing it?"*

## Results by area

| Area | Rating | Finding |
|---|---|---|
| The outcome exists | Red | Oracle has no "was chased" field. The best stand-in is "no action recorded and released within three days" |
| Enough of it | Red for price holds, Green for quantity-received holds | Price holds: only 38 of 475 cleared without help. Quantity-received holds: 210 cleared alone and 176 needed help **[Practice data]** |
| Quality | Yellow | The stand-in label is wrong on 1 in 4 holds it calls "cleared alone" (87 of 336). 41% of release reasons are "Other" **[Practice data]** |
| Known on the hold day | Green | Use hold reason, hold date, quantity billed and quantity received. Leave out release date, release reason and the action flag, which are known only after release |
| Access | Yellow | A repeatable Oracle extract and an owner for the hold data are not yet confirmed |
| Cost to fix labels | Green | About $1,260 to confirm 336 holds by hand **[Estimate]**, or log every chase from now on |

**The data supports a model only for quantity-received holds**: 386 of 903, or 43%.

## Phase I stop tests

| Test | Result | Outcome |
|---|---|---|
| 1. "No action" releases actually chased | 229 of 558 (41%), about 12 in a review of 30 **[Practice data]** | **Stop** (limit: 10 in 30) |
| 2. Releases with the reason "Other" | 41% **[Practice data]** | Pass (limit: 50%) |
| 3. Months of usable history | 14 **[Practice data]** | Pass (minimum: 12) |
| 4. Fixes remove most holds | The receiving fix removes up to 201 of the 386 holds in scope (52%) **[Practice data]** | **Stop** for the narrowed scope |
| 5. A payback the sponsor accepts | About 150 years on the narrowed scope (see below) | **Stop** |

## What the narrowed scope is worth

This assumes discounts are spread evenly across hold types. Nobody has checked that yet.

| Scope | Share of holds | Discounts a month | Net a year | Payback on $60,000 |
|---|---|---|---|---|
| All holds (Day 2 plan) | 100% | 30 | $21,000 | 2.9 years |
| Quantity-received holds only | 43% | 12.8 | About $400 | About 150 years |
| Quantity-received holds, after the receiving fix | 20% | 6.1 | -$7,600 | Never |

All figures are **[Estimate]**: $100 a discount, $15,000 running cost, $60,000 one-time cost. They leave out ongoing label checks of about $12,000 a year; with them, every net figure falls by that amount.

**The key finding:** the only holds the data can support are the same holds the no-cost receiving fix removes. Once the fix is in, the model loses money every year.

## Expected concerns

| Stakeholder | Likely concern | Response |
|---|---|---|
| Finance Controller | "We are giving up $36,000 a year of discounts" | The $36,000 was never measured, and the free sort by discount date stays, recovering discounts at no cost. The Controller's own payment terms report decides whether the case reopens |
| Receiving Manager | "The fix moves work onto my team" | Posting receipts on arrival is the single biggest saving. It needs Receiving's time, so agree staffing before week 4 **[Judgment]** |
| Executive Sponsor | "We committed to an AI project" | Phase II did its job: it stopped a weak case for about $10,000 instead of $60,000. The "log every chase" habit keeps the door open for a better case later |
| AP Manager | "AP still has to work the holds" | The process fixes remove up to 270 holds (30%) and up to $23,700 a year of staff time **[Estimate]**. The model would have saved no staff time |

## Conditions to reopen the model case

Reopen only if **all** of these are true:

1. The payment terms report shows at least $27,000 a year of recoverable discounts on quantity-received holds that remain after the receiving fix: $15,000 running cost plus about $12,000 of label checks. **Owner:** Finance Controller. **Due:** week 1.
2. Twelve months of logged chases give clean labels, counted from when the process fixes are stable (about week 6), with a seasonality check after the first quarter-end. **Owner:** AP Manager. **Due:** about month 14.
3. A repeatable Oracle extract is confirmed. **Owner:** Oracle Lead.

## Sponsor decision

- [ ] **Close the model case, keep the process fixes and reopen only on the conditions above (recommended)**
- [ ] Fund label clean-up ($1,260) and proceed with quantity-received holds only
- [ ] Other

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |
| Receiving Manager | | | |
