# Go-Live Checklist: Invoice Exception Model

**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-18
**Status:** **Not ready. 0 of 25 items closed.** No model is approved, and the match rules stay in use
**For:** the sponsor, who makes the decision at each stop

**How to use it:** work in order. **Do not start a stage until the one before it is closed.** An item is closed only when the evidence exists and the owner has signed. "Designed" or "practiced on synthetic data" is not closed.

## Stage 1: is there anything to deploy?

| # | Item | Evidence | Owner | Today |
|---|---|---|---|---|
| 1 | One month of real invoices shows a loss that a change to the rules cannot fix | Test report | Project manager | **No.** Not started |
| 2 | That loss is clearly more than the $15,000 yearly running cost **[Estimate]** | Confirmed dollars | Finance Controller | **No** |
| 3 | Freight is its own field in the extract | Sample of real bills | Data owner | **No.** Proven on practice data only |
| 4 | Acceptance criteria, with the cost of each mistake, approved before testing | Signed criteria | Finance Controller | **No.** Sponsor approved the criteria; the dollar values are open |
| 5 | A model passes them on a newly sealed batch | Test record | Model owner, confirmed by someone else | **No.** v0.1 was a no-go |

**STOP 1. Sponsor:** is there a proven loss, and a model that fixes it? If not, stop here and keep the rules.

## Stage 2: are the people and systems ready?

| # | Item | Evidence | Owner | Today |
|---|---|---|---|---|
| 6 | Real owners and back-ups named, and they accept | Signed list | Sponsor | **No.** Names are fictional |
| 7 | Someone independent of the model owner confirms test results | Named person | Sponsor | **No** |
| 8 | Written decision: if scoring fails, does the payment run go ahead on the rules? | Signed memo | Finance Controller | **No** |
| 9 | Data access and retention approved | Approval | Data Protection Officer, data owner | **No** |
| 10 | Approved hosting, with DEV, TEST and PROD | IT acceptance | IT support | **No** |
| 11 | Decision log in a central database, and a restore tested | Test record | IT support | **No.** The practice app keeps it in one browser |
| 12 | Nightly job scheduled, with data checks that fail safe | Test record | IT support | **No** |
| 13 | All ten monitoring checks running and saving a record, and each alert made to fire once | Test record | Model owner, IT support | **No.** Five are built, not scheduled |
| 14 | Switch to the rules and back, in TEST and PROD, in under 30 minutes | Timed test | IT support | **No** |
| 15 | Incident runbook rehearsed, including reaching the AP process owner at night | Timed rehearsal | AP process owner | **No.** Drafted only |
| 16 | IT accepts support | Signed handover | IT support | **No** |

**STOP 2. Sponsor:** can we run it safely, and turn it off quickly? If yes, start 4 weeks of shadow running **[Judgment]**.

## Stage 3: shadow running, before any clerk sees it

| # | Item | Evidence | Owner | Today |
|---|---|---|---|---|
| 17 | It meets the acceptance criteria on live invoices | Shadow report | Model owner, confirmed by someone else | **No** |
| 18 | Scoring finished before every payment run | Job log | IT support | **No** |
| 19 | Alert limits confirmed against normal weeks and a month-end | Updated limits | AP process owner | **No** |
| 20 | Pilot clerks passed the sign-off test: 18 of 20, at 20 seconds or more **[Judgment]** | Test scores | AP process owner | **No.** One untrained trial scored 8 of 20 |
| 21 | Pilot clerks have time for the work, agreed with their manager | Written agreement | AP process owner | **No** |

**STOP 3. Sponsor:** start the 6-week pilot **[Judgment]** with one AP team?

## Stage 4: pilot, before full use

| # | Item | Evidence | Owner | Today |
|---|---|---|---|---|
| 22 | Override rate between 2% and 30%, and every seeded test invoice stopped | Weekly reports | AP process owner | **No** |
| 23 | No payment error linked to the model | Incident log | AP process owner | **No** |
| 24 | Good invoices wrongly held, reported by vendor size | Fairness report | Model owner | **No** |
| 25 | Savings confirmed against the rules, on the same invoices | Signed figures | Finance Controller | **No** |

**STOP 4. Sponsor:** full use, a longer pilot, or stop?

## No exceptions

Approved by the sponsor on 2026-12-18 (practice role). These cannot be waived to meet a date: **1, 5, 8, 14 and 23.** Without them, we would be deploying something unproven, or something we cannot turn off safely.

## Sign-off

| Stop | Decision | Sponsor | Date |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |

**Sources:** [Phase V gate](08-phase-5-evaluation-gate.md) | [Deployment plan](13-deployment-and-support-plan.md) | [Monitoring and retraining plan](09-monitoring-and-retraining-plan.md) | [Incident runbook](16-incident-runbook.md) | [Human-in-the-loop design](09-hitl-design-invoice-triage.md)

The Window 20 supplier report is not covered here. It has its own [pilot design](15-pilot-design-window-20-report.md).
