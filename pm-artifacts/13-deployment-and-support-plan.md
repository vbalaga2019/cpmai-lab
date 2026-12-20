# Deployment and Support Plan: Invoice Exception Model

**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-18
**Status:** Draft for discussion. **No model is approved for deployment.** The Phase V gate was a no-go for classifier v0.1 (2026-12-17), and the Track 3 practice model was stopped the same day. This plan applies only if a model passes a new Phase V gate later.
**Reviewed:** by the IT operations manager (role play), 2026-12-18. Their gaps are added in [Operational readiness](#operational-readiness-it-operations-review) and marked in the RACI, support model and rollback plan.
**Data:** Synthetic practice lab. Durations and limits are **[Judgment]** placeholders for the sponsor to set; costs are **[Estimate]**.
**Related:** [Phase V evaluation gate](08-phase-5-evaluation-gate.md), [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Clerk screen design](11-clerk-screen-design.md), [Clerk review app](12-clerk-review-app.md)

## Decision requested

None now. If a model is approved later, the sponsor would be asked to approve five things before go-live:

1. A deployment in stages: shadow, then pilot, then full use. Each stage needs its own go decision.
2. Named people, each with a back-up, for the four roles in the RACI below. The names shown there are fictional.
3. The rollback rule: **the match rules are always one setting away**, and the AP process owner can switch back without waiting for a meeting.
4. A training sign-off test that every clerk passes before working the live queue.
5. **Operational acceptance by IT operations before the pilot.** IT does not take on support until the checklist in Operational readiness is complete.

## Entry conditions

Deployment planning starts only when all three Phase V reopen conditions are met:

1. The real-invoice test shows a loss that a change to the rules cannot fix.
2. That loss is clearly more than the $15,000 yearly running cost **[Estimate]**.
3. The Finance Controller approves the acceptance criteria before a new model is tested on a newly sealed batch, and the model passes them.

## Deployment approach

The model runs **outside Oracle** and is **read-only**. It reads a nightly extract and writes a ranked review queue. It never releases a hold, places a hold or changes a payment. Oracle's match rules keep running unchanged throughout.

| Stage | What happens | Who sees the output | Length | Go to the next stage when |
|---|---|---|---|---|
| **1. Shadow** | The model scores every invoice. Clerks keep working the normal queue | Project team only | 4 weeks **[Judgment]** | It meets the Phase V criteria on live invoices, and scoring finishes before every payment run |
| **2. Pilot** | One AP team uses the review screen. The rest of AP works as today | Pilot clerks, AP lead | 6 weeks **[Judgment]** | Override rate between 2% and 30%, every seeded test invoice caught, no payment errors linked to the model |
| **3. Full use** | All AP clerks use the review screen | All of AP | Ongoing | Monthly review by the AP process owner and the model owner |

**The pilot is where IT operations takes on support,** because it is the first time the model's output reaches a clerk. Operational acceptance (below) must pass before stage 2.

**Each go decision is the sponsor's,** based on evidence from the AP process owner. The model owner presents the results, but does not approve their own model.

## Human-in-the-loop design

The full design is in [artifact 09](09-hitl-design-invoice-triage.md). In short:

- **The model sorts, explains and suggests. A named person makes every decision that affects payment.**
- **The clerk sees the evidence, not a bare score:** the PO price, billed price and the gap, ordered, billed and received units, and a risk band with its track record. This is designed to make a flag checkable without leaving the screen. That is not yet proven: in the one trial so far, an untrained reviewer had this evidence and got 8 of 20 right (see [Training for AP staff](#training-for-ap-staff)).
- **Every decision needs a reason code,** whether the clerk agrees with the model or not.
- **Second approval:** releases over $10,000 and every duplicate flag go to the AP lead **[Judgment]**.
- **Checks against rubber-stamping:**
  - seeded test invoices in the queue each week
  - a monthly blind sample, where clerks decide holds without seeing the model's suggestion
  - time per decision watched for every clerk

**Why the last check matters.** In the practice lab, 10 decisions made 0.3 seconds apart all matched the answer key. They proved nothing about judgement.

## RACI

**R** = does the work, **A** = accountable (one per row), **C** = consulted, **I** = informed. The sponsor sets policy and makes the stage go decisions above. The sponsor and the Controller are two people (decided 2026-12-20).

| Activity | Model owner | AP process owner | IT support | Data owner |
|---|---|---|---|---|
| Nightly extract delivered complete and on time | I | I | R | **A** |
| Scoring job runs before the payment run | C | I | **A/R** | C |
| Review screen available, with access for the right clerks | I | C | **A/R** | I |
| Decisions on flagged invoices | I | **A** | I | I |
| Monitoring model quality (override rate, drift, misses found later) | **A/R** | C | I | C |
| Reviewing reports of wrong flags | **A/R** | C | I | C |
| Notice to the model owner before an AP policy change | C | **A/R** | I | I |
| Monthly sample of invoices the model did not flag | I | **A/R** | R | I |
| Retraining and threshold changes | R | **A** | C | C |
| Rollback to the match rules | C | **A** | R | I |
| Source data quality (PO prices, receipts, supplier master) | C | C | I | **A/R** |
| Training and sign-off for AP staff | C | **A/R** | I | I |
| Decision log stored centrally, backed up and restorable | I | I | **A/R** | C |
| Retention rules and read access for the decision log | I | C | R | **A** |
| Servers, patching and security updates to the model's software libraries | C | I | **A/R** | I |
| Quarterly access review: who can use the screen and who can change the model | I | **A** | R | I |
| Change records for retrains, threshold changes and rollback | R | C | **A** | I |
| Impact check before each Oracle update or extract change | C | I | R | **A** |

The last six rows were changed or added after the IT operations review.

**Named owners [Practice data].** All names are fictional. They show what a complete plan looks like; real people must be named, and must accept the role, before the pilot.

| Role | Owner (fictional) | Back-up (fictional) | Position |
|---|---|---|---|
| **Model owner** | Dana Reyes | Theo Lindqvist | Data scientist; the back-up comes from the third-line support contract |
| **AP process owner** | Marcus Oyelaran | Helen Abara | AP Manager; the back-up is an AP lead |
| **IT support** | Priya Nair | Tom Kessler | IT operations analysts, both trained on the rollback |
| **Data owner** | Elena Fischer | Samuel Ortiz | Procurement data lead; the back-up is a master data analyst |

- **No one holds two roles, as owner or back-up.** That keeps the segregation of duties below in place when someone is away.
- **The back-up has the same authority as the owner during an absence,** including the AP process owner's right to order a rollback.
- **Review the names** at each stage go decision, and whenever someone changes jobs.

**Segregation of duties.** The model owner cannot approve payments. The AP process owner cannot edit the model. Someone other than the model owner confirms that each retrain passed its criteria, as artifact 10 requires.

## Support model after go-live

| Level | Who | Handles | Response target **[Judgment]** |
|---|---|---|---|
| **1. First line** | AP lead | Clerk questions, "how do I read this flag", wrong-flag reports | Same working day |
| **2. Application** | IT support (service desk queue) | Scoring job not finished, screen down, access, extract failures | 2 hours on a payment-run day; next working day otherwise |
| **3. Model** | Model owner | Flags that look systematically wrong, drift alarms, retraining | Triage within 2 working days |
| **Data** | Data owner | Wrong PO prices, missing receipts, supplier master errors | Agreed per issue |

**Priorities, tied to the payment run** (added after the IT operations review) **[Judgment]**

| Priority | Example | Response | Action |
|---|---|---|---|
| **P1** | Scoring not finished 2 hours before the payment-run cut-off; a flagged duplicate about to be paid | 30 minutes | Fall back to rules-only for this run; AP process owner told at once |
| **P2** | Screen down on a working day; extract incomplete | 2 hours | Clerks work the Oracle hold list as today |
| **P3** | One clerk without access; a wrong-flag report | Next working day | Normal queue |
| **P4** | Questions and change requests | 5 working days | Normal queue |

- **Support hours.** Business hours, plus an on-call IT contact on the night before each payment run, when the scoring job runs **[Judgment]**. No 24x7 support: the fallback is the rules, which already run in Oracle.
- **One person is not a support model.** The team plan contracts a data scientist rather than hiring one. Before go-live, the model owner names a back-up, and any contract includes third-line support with the same 2-working-day triage.
- **Tickets go through the normal service desk,** with categories "AP model: job", "AP model: screen", "AP model: data" and "AP model: wrong flag", so the monthly review can count them.

- **Hypercare.** For the first 4 weeks of each stage **[Judgment]**, the model owner and IT support join a 15-minute daily check-in with the AP lead.
- **Payment-run rule.** If scoring has not finished by the cut-off, the queue falls back to the match rules sorted by discount date, and the payment run proceeds. The Controller must confirm this rule in writing before go-live (open question 2 in artifact 09).
- **Monthly review.** The AP process owner and the model owner look at:
  - override rate for the team and by risk band
  - seeded-case catch rate, for the team
  - time per decision, for the team
  - wrong-flag reports
  - misses found later
  - results of the monthly sample of unflagged invoices
  - AP policy changes planned for the next quarter
- **No individual clerk's results go to this review.** The [clerk rule](19-privacy-impact-assessment-track-3.md) (approved 2026-12-19) keeps them for coaching, seen only by the clerk and the AP lead.

## How a clerk reports a wrong flag

A wrong flag comes in one of two kinds: **flagged, but fine**, or **passed, but a problem was found later**.

1. **Flagged, but fine.** The clerk chooses **Approve** with the reason code that explains it, for example "Goods now received in full". If none fits, they choose **Other** and write one sentence. Nothing else is needed: the decision log records the disagreement.
2. **Passed, but a problem was found later** (a missed exception). The clerk tells the AP lead the same day. The AP lead logs it in the service desk queue as a "model miss", with the invoice number and what went wrong.
3. **Urgent.** If a wrong flag or a miss could cause a wrong payment in the next run, the AP lead calls the AP process owner directly. The AP process owner decides whether to hold the run or roll back.
4. **Weekly.** The model owner reviews every disagreement and every reported miss, sorts them into "model wrong", "data wrong" or "clerk wrong", and passes data problems to the data owner.
5. **Feedback to the clerk.** Each reported miss gets an answer within 2 weeks **[Judgment]**, so clerks see that reporting changes something.

**Why this matters beyond fixing errors.** Phase II closed the triage model because Oracle never recorded whether a hold was chased. Reason codes and wrong-flag reports create that missing label. The practice lab showed that an answer key says what is wrong, not what to do: all 353 quantity holds whose goods arrived later were labelled "quantity short", yet the right action was to approve them. Only clerk decisions capture that.

## Controls for policy changes and missed exceptions

Added 2026-12-18. The override rate only shows problems a clerk can see. If AP loosens a policy, clerks release the extra flags and the rate rises. If AP tightens a policy, the invoices that should now be held never reach the queue, and the rate stays flat.

**Control 1: notice before any AP policy change**

- **What counts:** price or quantity tolerances, the match type (2-way or 3-way), approval limits, and the rules for invoices without a PO or possible duplicates.
- **Notice:** the AP process owner tells the model owner and IT support in writing at least 10 working days before the change takes effect **[Judgment]**.
- **Before the effective date:** the model owner checks whether past labels still match the new policy and re-runs the acceptance tests on cases labelled under it. IT support confirms that the Oracle match rules are being updated for the same date.
- **If the check is not finished in time,** the queue runs rules-only from the effective date. This is safe only if the match rules already follow the new policy.

**Control 2: monthly sample of invoices the model did not flag**

- **Sample:** 50 invoices a month **[Judgment]** that the model passed: 25 chosen at random, and 25 close to a limit, such as a price gap just inside the tolerance.
- **Who:** IT support draws the sample, and an AP lead checks each invoice against the PO, the receipts and current policy. The model owner does not choose or check the invoices.
- **When:** before those invoices are paid, where timing allows, so that an error can still be stopped.
- **If a miss is found:** log it as a "model miss" (see [How a clerk reports a wrong flag](#how-a-clerk-reports-a-wrong-flag)). Two or more misses with the same cause in one month trigger a rollback review **[Judgment]**.
- **Limit:** a small sample finds common problems, not rare ones. Even 50 random invoices with no misses would only suggest a miss rate below about 6%, and this sample has 25.

This is separate from the 5% sample of Low-band releases in [artifact 09](09-hitl-design-invoice-triage.md), which covers invoices that did reach the queue.

## Rollback plan

**What rolling back means:** the review screen returns to the match rules, sorted by discount date. That is how AP works today, so no new process is needed. The previous model version is kept, but **the rules are the safe fallback**, because the previous model may be just as stale.

| Trigger **[Judgment]** | Who decides | Within |
|---|---|---|
| A seeded bad invoice is released, or a flagged duplicate is paid | AP process owner | Same day |
| Override rate above 30%, or below 2% with signs of rubber-stamping | AP process owner, after the model owner reviews | 1 week |
| Scoring fails before two payment runs in a row | AP process owner | Immediately before the next run |
| A data change the model was not trained on (new invoice format, new ERP field) | Model owner recommends; AP process owner decides | Before the change goes live |
| An AP policy change takes effect before the model has been checked against it | AP process owner | Before the effective date, or the same day if found late |
| Two or more misses with the same cause in one monthly sample of unflagged invoices | AP process owner, after the model owner reviews | 1 week |
| The sponsor withdraws approval | Sponsor | As directed |

**Steps:**
1. The AP process owner instructs IT support to switch the queue setting to "rules only". IT support raises an **emergency change** record and makes the switch. Only IT support can change the setting, and the switch is logged.
2. IT support confirms the switch, and that the next queue is built by the rules.
3. The AP lead tells the clerks. Work continues on the same screen without the model's band and suggestions.
4. Decisions already made stay valid and stay in the decision log. Nothing is undone.
5. The model owner writes a short incident note within 5 working days **[Judgment]**: cause, invoices affected, and the fix.
6. **Turning the model back on needs a new sponsor go decision,** on the same evidence as a pilot.

**After a rollback, the model is not deleted.** The model file, its training data snapshot and the decision log are kept, so the incident can be investigated and audit can still trace every decision.

**Rollback test.** Before the pilot starts, switch to rules-only and back once, in TEST and again in production, and time it. The target is under 30 minutes **[Judgment]**.

## Operational readiness (IT operations review)

Added after review by the IT operations manager (role play, 2026-12-18). **Before this, the plan said what the model does, not what IT would be running, where, when, or how anyone would know it has broken.**

### What IT would be running

| Item | Requirement | Why |
|---|---|---|
| **Hosting** | An approved, access-controlled server or cloud workspace, not a laptop. The practice lab ran on a local computer | It needs patching, backups and named administrators like any production system |
| **Environments** | DEV, TEST and PROD, with the same model file promoted from TEST to PROD unchanged | The lab rebuilds files byte for byte; production must prove the deployed file is the tested one |
| **Decision log** | A central database with server-stamped UTC times. In the practice app it lives in one browser | A clerk clearing their browser would erase the audit trail |
| **Software** | The Python version and libraries pinned, scanned for security issues and patched quarterly **[Judgment]**, with a re-test after each patch | A library update can change a model's results without anyone touching the model |
| **Sign-in** | Company single sign-on. A read-only service account for the Oracle extract, with its password held in the company's secrets vault | Ties each decision to a named clerk; the model can never write to Oracle |

### When it runs

| Step | Latest finish **[Judgment]** | If it is late |
|---|---|---|
| Oracle extract lands | 01:00 | Scoring waits up to 2 hours, then P1 |
| Data checks pass (below) | 01:30 | Rules-only queue for the day |
| Scoring finishes and the queue is published | 03:00 | Rules-only queue for the day |
| Clerks start work | 08:00 | — |
| Payment-run cut-off | Set by AP | P1 if the queue is not ready 2 hours before |

The job runs in the company's job scheduler, not as a script someone starts by hand, and each step only starts when the one before it has succeeded.

### Checks before scoring (fail safe, not fail open)

Before scoring, the job checks the extract. **If any check fails, it publishes the rules-only queue and raises a ticket.** It never scores bad data and presents the result as normal.

| Check | Fails when **[Judgment]** |
|---|---|
| Row count | Below 50% or above 200% of the same weekday's average |
| Required fields | Any of PO price, invoice price, quantity or supplier is blank on more than 2% of rows |
| New values | A supplier, currency or unit of measure the model has never seen, on more than 5% of rows |
| Freshness | The newest invoice date is older than the last working day |

### Monitoring and alerts

| Alert | Goes to | How |
|---|---|---|
| Job failed or late | IT on-call | Service desk ticket at P1 or P2, and a phone alert at night |
| Data check failed | IT support and data owner | Ticket at P2 |
| Screen not responding (checked every 5 minutes in working hours) | IT support | Ticket at P2 |
| Share of invoices flagged over the last 5 working days is more than 5 percentage points above or below its average for the 4 weeks before (limit approved by the sponsor, practice role, 2026-12-18) | Model owner and IT support; AP process owner told | Ticket at P2 |
| Weekly drift and override report | Model owner and AP process owner | Email report; no ticket unless a stop rule is hit |

**When the flag-rate alert fires** (added 2026-12-18). A sudden drop is not good news until someone explains it. The checks before scoring catch blank fields, but not fields filled with a believable wrong value, and the override rate covers only invoices that were flagged.

1. **Check in this order:** the data feed, then releases and settings, then AP policy and the mix of invoices, and only then a real improvement.
2. **Compare with the match rules.** If their holds stayed near normal, suspect the model or its feed. If both moved, suspect shared source data or a real business change.
3. **If the cause is not clear before the next payment run,** the AP process owner decides whether to switch to rules-only. That helps only if the data the rules use is sound.
4. **After a drop, sample that week's unflagged invoices,** starting with any not yet paid.

The 4 weeks of shadow running supply the first average.

**Same limit, different comparison.** The practice monitor (`notebooks/10_monitor.py`) also uses 5 points, but compares a batch with the model's training data. Comparing with recent weeks catches a sudden change. Comparing with the training data also catches a slow one, which a moving average would hide.

### Backup and recovery

| Item | Backed up | Can be restored within **[Judgment]** | Most data that could be lost |
|---|---|---|---|
| Decision log | Nightly, plus a transaction log | 4 hours | 15 minutes of decisions |
| Model files and training snapshots | On each new version | 1 working day | None: each version is kept |
| Queue for the day | Not backed up | Rebuilt by re-running the job, or by falling back to the rules | None |

Restore the decision log once in TEST before the pilot, and once a year after that.

### Change and release

- **Retrains go through the normal change process,** as a pre-approved standard change if they meet artifact 10's guardrails, and as a normal change otherwise.
- **No model changes during month-end and quarter-end close freezes.** A rollback is the only exception, as an emergency change.
- **Oracle updates are the biggest outside risk.** Before each Oracle quarterly update, or any change to the extract, the data owner checks the extract in TEST and the model owner re-runs the acceptance tests. If they can't finish in time, the model runs rules-only until they do.

### Handover to support

IT operations accepts the service only when every item is done:

- [ ] Run book: how to restart the job, rerun a day, switch to rules-only and back, restore the log
- [ ] Rollback test passed in TEST and PROD, in under 30 minutes
- [ ] Decision log restore tested
- [ ] Alerts tested by forcing each one to fire once
- [ ] Back-up model owner named, and any third-line support contract signed
- [ ] Service desk categories and priorities set up
- [ ] Access review completed, with no developer access to PROD
- [ ] Two IT support staff trained, and one of them has done a rollback

### Running effort and end of life

- **IT effort.** About 2 days a month for the job, patching, access reviews and tickets, plus 5 days for each Oracle update cycle **[Estimate]**. This is part of the $15,000 a year running cost in the Phase V memo. If it is not, that cost is understated and the business case gets worse.
- **Retiring the model.** If the sponsor ends the model, IT switches to rules-only permanently, removes access and the scheduled job, and keeps the decision log and the last model version for the audit retention period. Retirement is a planned change, not a rollback.

## Training for AP staff

| Audience | Content | Length **[Estimate]** | Sign-off |
|---|---|---|---|
| **AP clerks** | Reading a flag: the reason, the evidence box, and red against grey gaps. What the track record and "Too few past cases to judge" mean. Using the reason codes. Two rules missed most in the trial below: goods received does not settle a price gap, and a true duplicate goes back to the supplier. Reporting a wrong flag. Why speed is watched | 2 hours, plus a 20-invoice practice test | Pass the practice test (below) |
| **AP leads** | Everything above, plus second approvals, first-line support, logging model misses, and the weekly review of overrides | 3 hours | Run one weekly review with the model owner |
| **AP process owner** | Everything above, plus the monitoring report, the stop rules, the rollback decision and the stage go criteria | 2 hours with the model owner | Take part in the rollback test |
| **IT support** | Scoring job, extract checks, switching to rules-only, access, the run book, restoring the decision log | 4 hours, at least two people | Perform the rollback test |

**Clerk sign-off test.** The test is 20 practice invoices, built so that a careful clerk overrules the model on some of them. The practice lab's test mode (artifact 12, added in version 11) is the template.

| Measure | Pass mark **[Judgment]** |
|---|---|
| Decisions right | 18 of 20 or more |
| Correct overrules where the model was wrong | All |
| Median time per decision | 20 seconds or more, so the evidence was actually checked |

A clerk who fails retrains with the AP lead before working the live queue.

**Trial of the sign-off test (2026-12-18) [Practice data].** The project's program manager took the test without the training above and missed all three pass marks.

| Measure | Pass mark | Trial result |
|---|---|---|
| Decisions right | 18 of 20 or more | 8 of 20 |
| Correct overrules where the model was wrong | All | 6 of 9 |
| Median time per decision | 20 seconds or more | 9 seconds |

- **Wrong overrules are the bigger risk.** The reviewer approved 7 invoices that should have stayed on hold, with $5,966 at risk. Five of them were price holds, and three of those were approved because the goods had arrived.
- **The evidence was on the screen each time.** Showing it was not enough, which is the case for the training time and the pass mark.
- **Limits.** This was one untrained person, 20 invoices chosen to contain disagreements, and practice data. It shows that the test can catch a weak review. It does not show how often trained AP clerks would be wrong, or that 18 of 20 is the right mark.
- **Before the pilot,** try the test on two or three trained clerks, then confirm the pass mark. A retest always uses different invoices.

Full results: [Clerk review app](12-clerk-review-app.md), version 11.

**The key training message:** the model makes the same call as the rules on most invoices. The clerk's value is in the cases where it shouldn't, such as goods that have since arrived, a flagged duplicate that is a genuine invoice, or a price gap within policy. The opposite mistake costs more: approving a flag that was right releases the payment.

## Open questions for the sponsor

1. Who are the real model owner, AP process owner, IT support contact and data owner, and their back-ups? The names in the RACI section are fictional.
2. Are the stage lengths (4 weeks shadow, 6 weeks pilot) long enough to include a month-end and a quarter-end?
3. If scoring fails before a payment run, does the run proceed on the rules? (Also open in artifact 09.)
4. Should "dollars at risk" include price gaps within the 2% allowed? This is open with the Finance Controller since clerk app version 9, and it changes how the queue is sorted.
5. Does the sign-off test pass mark of 18 of 20, at 20 seconds or more per decision, suit your AP team? The one trial so far, by an untrained reviewer, scored 8 of 20 at 9 seconds.
6. Does IT's effort, about 2 days a month plus 5 days per Oracle update, fit inside the $15,000 a year running cost, or is that figure too low?
7. Who in IT operations owns the job schedule, and does the company scheduler already run Oracle extracts at night?
8. On payment-run nights, is an on-call IT contact enough, or does AP want someone available until the run completes?
9. Are 10 working days' notice of a policy change and a monthly sample of 50 unflagged invoices right for AP, and does the AP lead have time to check the sample?
10. The flag-rate limit is set at 5 points. Should the live alert compare with recent weeks, with the training data, or with both? Shadow running will show how much the rate normally varies, including at month-end.
