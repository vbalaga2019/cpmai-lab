# Scope Statement: Finding Steady Supplier Overcharges (Track 3)

**Methodology:** CPMAI Phase I, Business Understanding
**Date:** 2026-12-17
**Status:** Approved by the sponsor on 2026-12-17 (practice role). Confirmations from the AP Manager and Finance Controller are still open
**Evidence:** [LEARNINGS.md, Day 7](../LEARNINGS.md)

> **Practice case.** The company is fictional and the data is synthetic. This track practices the method. It does not reopen the no-go decisions on hold triage (Track 1) or the AI assistant (Track 2).

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm with the named owner.

## The problem

Our match rules hold a bill priced more than 2% over the purchase order (PO). A supplier who charges 1.0% to 1.9% over on many bills is never held. In our test, the rules missed all 100 bills of this kind, worth $4,970 in overcharges **[Practice data]**.

## Scope in one sentence

Deliver a supplier report, with no AI, that lists suppliers who repeatedly bill just under the tolerance, and build one practice model that must beat that report to be considered for use.

## In and out of scope

| In scope | Out of scope |
|---|---|
| The supplier report: 10 or more passed bills priced 1% to 2% over the PO | Changing the match rules or the 2% tolerance |
| Testing a cutoff based on the share of a supplier's bills, because the current one over-lists large suppliers | Duplicates, wrong POs, and freight or unit errors: the rules caught 297 of 300 **[Practice data]** |
| One practice model that ranks suppliers for review | Holding, blocking or changing any payment automatically |
| Comparing both on money lost, suppliers wrongly listed, and vendor size | Contacting suppliers or recovering money: AP and Procurement own this |
| Practice documents for evaluation, deployment and monitoring | Real company data, a live Oracle connection, or a real go-live |

**Who acts:** an AP analyst checks each listed supplier against the contract before anyone challenges them. A listing is a reason to look, not proof.

## Deliverables

| Deliverable | When |
|---|---|
| Solution sketch, team and skills plan, data requirements, Phase I and II gates | Day 7 |
| Supplier report with its final cutoff, and one candidate model | Day 8 |
| Evaluation on data neither has seen, with a go/no-go | Day 9 |
| Deployment, monitoring and fallback plan, if Day 9 is a go | Day 10 |

## Success criteria (approved by the sponsor; Finance Controller to confirm)

The supplier report is the bar. Today it finds all 5 overcharging suppliers **[Practice data]**.

| Measure | Report today | The model must reach |
|---|---|---|
| Overcharging suppliers found | 5 of 5 | All of them |
| Overcharge already paid when the supplier is listed | 48% | 24% or less (half of today) |
| Honest suppliers wrongly listed | 3 of 95 (3%) | 3% or less |
| Large honest suppliers wrongly listed | 2 of 16 | No worse than the report |

**Stop the model** if it misses any of these on unseen data, or if the report with a better cutoff reaches the same targets. The report then stands alone, and that counts as a successful result.

**Meeting the targets is not a business case.** Scaled to 60,000 invoices, about $28,800 a year is overpaid before listing. With half recovered later, about $14,400 is left for a perfect model to save. Running a model costs about $15,000 a year, plus $50,000 to build **[Estimate]**. On these numbers, the model would not be funded.

## Assumptions

| Assumption | If it is wrong | Confirm with |
|---|---|---|
| About 2% of bills carry a steady overcharge (made up for the test) | The savings rise or fall with it | Procurement |
| Half of any overpayment is recovered later | More recovery weakens the case, less strengthens it | Finance Controller |
| The PO price is the agreed contract price | The report lists suppliers who did nothing wrong | Procurement |
| AP has time to check the listed suppliers | Listings pile up and nothing is saved | AP Manager |

## Constraints

- **Synthetic data only,** and no real supplier names.
- **Too few examples so far.** Five overcharging suppliers cannot train and test a model. Day 8 needs new batches, with a separate one sealed for the Day 9 evaluation.
- **The current batch is used up for final testing,** because the report was checked against it.
- **No new budget.** Work uses the existing local tools.

## Main risks

| Risk | Response |
|---|---|
| We make the data harder until a model wins | Fix the data settings and success criteria before building the model |
| Large suppliers are listed for sending more bills | Test the share-based cutoff and report results by vendor size |
| An honest supplier is accused | A person checks the contract first |

## Decisions

1. **Sponsor:** approve the scope, including a practice model that may never be used. **Approved 2026-12-17.**
2. **AP Manager:** confirm the cutoff of 10 bills, and how many suppliers AP can check each month.
3. **Finance Controller:** approve the success criteria and the 50% recovery assumption.
