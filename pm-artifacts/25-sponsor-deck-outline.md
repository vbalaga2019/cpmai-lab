# Sponsor Deck Outline: Should AI Triage Invoice Holds?

**For:** an executive sponsor and a CFO, in a decision meeting of about 20 minutes
**Methodology:** CPMAI, all phases, final report
**Date:** 2026-12-20
**Deck:** [Should AI triage invoice holds?](https://claude.ai/artifact/THmQmvwp1nqgidKAdbHWR4) (private to the program manager) | [PDF copy, 2026-12-20](25-sponsor-deck.pdf), without speaker notes
**Status:** **Draft.** The order was agreed by the program manager on 2026-12-20. The ask has not been decided
**Related:** [Baseline](02-baseline.md) | [Phase V gate](08-phase-5-evaluation-gate.md) | [Risk register](11-risk-register.md) | [Go-live checklist](17-go-live-checklist.md)

> **Practice case.** The company is fictional, the data is synthetic and every cost is an estimate. The deck must say so on every slide.

**The message:** our free match rules already do this job, so don't fund the AI model. Fund one small test on real invoices, which could change that answer.

## The slides

| # | Headline | Content | Visual | Source |
|---|---|---|---|---|
| 1 | About 1 in 5 invoices stops for a manual check | 18% go on hold. Can AI cut that work, and is it worth paying for? | One large number | [Baseline](02-baseline.md) |
| 2 | Checking held invoices costs about $79,000 a year | Range $41,000 to $211,000. Staff time, not cash | Cost by vendor size | [Baseline](02-baseline.md) |
| 3 | We set a gate at every phase, and used them to say no | Six CPMAI phases, with each track's decision | Phase by track grid | [Decision index](21-decision-and-sign-off-index.md) |
| 4 | We built three things and approved none for live use | Classifier, supplier report (no AI), follow-up agent. The AI assistant was stopped on paper | Three columns | [Register](24-system-and-owner-register.md) |
| 5 | The AI model costs $15,000 a year more than free rules | Rules $81,422 a year, model $96,422 | Two bars | [LEARNINGS, Day 7](../LEARNINGS.md) |
| 6 | No threshold setting rescues the model | -$15,000 at all 17 settings from 0.10 to 0.90 | [Day 7 savings chart](08-savings-by-threshold.png), redrawn in the deck's colors | [Phase V gate](08-phase-5-evaluation-gate.md) |
| 7 | A person decides every time, but that check is unproven | Approval step and its weak points | Process flow | [Agent rules](18-agent-rules.md), [deployment plan](13-deployment-and-support-plan.md) |
| 8 | Eight risks block go-live today | The approved limit is 15. Top four shown | Short table | [Risk register](11-risk-register.md) |
| 9 | Four locks before production, and none is open | 0 of 25 items closed. Each lock opens only with a sponsor decision | Four columns | [Go-live checklist](17-go-live-checklist.md) |
| 10 | The ask: $5,400 plus IT time, and no AI spending | Up to 120 hours, IT time to be estimated, named owners, counsel first, and when we stop | Three decisions | [LEARNINGS, Day 7](../LEARNINGS.md), CFO challenge |

**With only five minutes:** show slides 2, 5, 8 and 10.

## Points to get right

- **Slides 2 and 5 use different totals.** $79,238 is review time only. $81,422 adds missed problems and false alarms, on a second batch of invoices.
- **The ask needs stop rules.** Offered on Day 7: savings under $5,400 a year, reviewer agreement (kappa) below 0.6 after one retry, or more than a quarter of invoices marked "can't tell".
- **The model has its own stop rule** (program manager, CIO practice, 2026-12-20): if the rules miss $15,000 a year or less, stop for good. That covers only the running cost. Repaying the $50,000 build in three years needs about $32,000 a year **[Estimate]**. The three years is an assumption for the CFO to confirm.
- **$5,400 is not the full cost.** It leaves out IT's time to extract the data, which nobody has estimated.
- **The data question needs an answer ready.** Extracts stay in an approved location, without bank details or tax IDs ([data inventory](03-data-inventory-and-labeling-plan.md)). The access list and deletion date are not set.
- **The CFO's four conditions still apply** (role play, 2026-12-17): use the real overcharge on each invoice, also test a 1.0% limit on a sample, use the PO price from the invoice date or stop, and agree names and dates first. Avoid year-end close.

## Likely challenge

| Who | Which slide will the CFO challenge hardest? |
|---|---|
| Claude | Slide 5 |
| Program manager | Not predicted yet |
