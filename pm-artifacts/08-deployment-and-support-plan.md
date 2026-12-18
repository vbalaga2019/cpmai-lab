# Deployment and Support Plan: Invoice Exception Model

**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-18
**Status:** Draft for discussion. **No model is approved for deployment.** The Phase V gate was a no-go for classifier v0.1 (2026-12-17), and the Track 3 practice model was stopped the same day. This plan applies only if a model passes a new Phase V gate later.
**Data:** Synthetic practice lab. Durations and limits are **[Judgment]** placeholders for the sponsor to set; costs are **[Estimate]**.
**Related:** [Phase V evaluation gate](08-phase-5-evaluation-gate.md), [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Clerk screen design](11-clerk-screen-design.md), [Clerk review app](12-clerk-review-app.md)

## Decision requested

None now. If a model is approved later, the sponsor would be asked to approve four things before go-live:

1. A deployment in stages: shadow, then pilot, then full use. Each stage needs its own go decision.
2. Named people for the four roles in the RACI below.
3. The rollback rule: **the match rules are always one setting away**, and the AP process owner can switch back without waiting for a meeting.
4. A training sign-off test that every clerk passes before working the live queue.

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

**Each go decision is the sponsor's,** based on evidence from the AP process owner. The model owner presents the results, but does not approve their own model.

## Human-in-the-loop design

The full design is in [artifact 09](09-hitl-design-invoice-triage.md). In short:

- **The model sorts, explains and suggests. A named person makes every decision that affects payment.**
- **The clerk sees the evidence, not a bare score:** the PO price, billed price and the gap, ordered, billed and received units, and a risk band with its track record. The clerk review app (artifact 12) showed this is what makes a flag checkable in under a minute.
- **Every decision needs a reason code,** whether the clerk agrees with the model or not.
- **Second approval:** releases over $10,000 and every duplicate flag go to the AP lead **[Judgment]**.
- **Checks against rubber-stamping:**
  - seeded test invoices in the queue each week
  - a monthly blind sample, where clerks decide holds without seeing the model's suggestion
  - time per decision watched for every clerk

**Why the last check matters.** In the practice lab, 10 decisions made 0.3 seconds apart all matched the answer key. They proved nothing about judgement.

## RACI

**R** = does the work, **A** = accountable (one per row), **C** = consulted, **I** = informed. The Controller (sponsor) sets policy and makes the stage go decisions above.

| Activity | Model owner | AP process owner | IT support | Data owner |
|---|---|---|---|---|
| Nightly extract delivered complete and on time | I | I | R | **A** |
| Scoring job runs before the payment run | C | I | **A/R** | C |
| Review screen available, with access for the right clerks | I | C | **A/R** | I |
| Decisions on flagged invoices | I | **A** | I | I |
| Monitoring model quality (override rate, drift, misses found later) | **A/R** | C | I | C |
| Reviewing reports of wrong flags | **A/R** | C | I | C |
| Retraining and threshold changes | R | **A** | C | C |
| Rollback to the match rules | C | **A** | R | I |
| Source data quality (PO prices, receipts, supplier master) | C | C | I | **A/R** |
| Training and sign-off for AP staff | C | **A/R** | I | I |
| Decision log kept for audit | I | C | R | **A** |

**Segregation of duties.** The model owner cannot approve payments. The AP process owner cannot edit the model. Someone other than the model owner confirms that each retrain passed its criteria, as artifact 10 requires.

## Support model after go-live

| Level | Who | Handles | Response target **[Judgment]** |
|---|---|---|---|
| **1. First line** | AP lead | Clerk questions, "how do I read this flag", wrong-flag reports | Same working day |
| **2. Application** | IT support (service desk queue) | Scoring job not finished, screen down, access, extract failures | 2 hours on a payment-run day; next working day otherwise |
| **3. Model** | Model owner | Flags that look systematically wrong, drift alarms, retraining | Triage within 2 working days |
| **Data** | Data owner | Wrong PO prices, missing receipts, supplier master errors | Agreed per issue |

- **Hypercare.** For the first 4 weeks of each stage **[Judgment]**, the model owner and IT support join a 15-minute daily check-in with the AP lead.
- **Payment-run rule.** If scoring has not finished by the cut-off, the queue falls back to the match rules sorted by discount date, and the payment run proceeds. The Controller must confirm this rule in writing before go-live (open question 2 in artifact 09).
- **Monthly review.** The AP process owner and the model owner look at:
  - override rate by clerk and by risk band
  - seeded-case catch rate
  - time per decision
  - wrong-flag reports
  - misses found later

## How a clerk reports a wrong flag

A wrong flag comes in one of two kinds: **flagged, but fine**, or **passed, but a problem was found later**.

1. **Flagged, but fine.** The clerk chooses **Approve** with the reason code that explains it, for example "Goods now received in full". If none fits, they choose **Other** and write one sentence. Nothing else is needed: the decision log records the disagreement.
2. **Passed, but a problem was found later** (a missed exception). The clerk tells the AP lead the same day. The AP lead logs it in the service desk queue as a "model miss", with the invoice number and what went wrong.
3. **Urgent.** If a wrong flag or a miss could cause a wrong payment in the next run, the AP lead calls the AP process owner directly. The AP process owner decides whether to hold the run or roll back.
4. **Weekly.** The model owner reviews every disagreement and every reported miss, sorts them into "model wrong", "data wrong" or "clerk wrong", and passes data problems to the data owner.
5. **Feedback to the clerk.** Each reported miss gets an answer within 2 weeks **[Judgment]**, so clerks see that reporting changes something.

**Why this matters beyond fixing errors.** Phase II closed the triage model because Oracle never recorded whether a hold was chased. Reason codes and wrong-flag reports create that missing label. The practice lab showed that an answer key says what is wrong, not what to do: all 353 quantity holds whose goods arrived later were labelled "quantity short", yet the right action was to approve them. Only clerk decisions capture that.

## Rollback plan

**What rolling back means:** the review screen returns to the match rules, sorted by discount date. That is how AP works today, so no new process is needed. The previous model version is kept, but **the rules are the safe fallback**, because the previous model may be just as stale.

| Trigger **[Judgment]** | Who decides | Within |
|---|---|---|
| A seeded bad invoice is released, or a flagged duplicate is paid | AP process owner | Same day |
| Override rate above 30%, or below 2% with signs of rubber-stamping | AP process owner, after the model owner reviews | 1 week |
| Scoring fails before two payment runs in a row | AP process owner | Immediately before the next run |
| A data change the model was not trained on (new invoice format, new ERP field) | Model owner recommends; AP process owner decides | Before the change goes live |
| The sponsor withdraws approval | Controller | As directed |

**Steps:**
1. The AP process owner instructs IT support to switch the queue setting to "rules only".
2. IT support confirms the switch, and that the next queue is built by the rules.
3. The AP lead tells the clerks. Work continues on the same screen without the model's band and suggestions.
4. Decisions already made stay valid and stay in the decision log. Nothing is undone.
5. The model owner writes a short incident note within 5 working days **[Judgment]**: cause, invoices affected, and the fix.
6. **Turning the model back on needs a new sponsor go decision,** on the same evidence as a pilot.

**Rollback test.** Before the pilot starts, switch to rules-only and back once, in TEST and again in production, and time it. The target is under 30 minutes **[Judgment]**.

## Training for AP staff

| Audience | Content | Length **[Estimate]** | Sign-off |
|---|---|---|---|
| **AP clerks** | Reading a flag: the reason, the evidence box, and red against grey gaps. What the track record and "Too few past cases to judge" mean. Using the reason codes. Reporting a wrong flag. Why speed is watched | 2 hours, plus a 20-invoice practice test | Pass the practice test (below) |
| **AP leads** | Everything above, plus second approvals, first-line support, logging model misses, and the weekly review of overrides | 3 hours | Run one weekly review with the model owner |
| **AP process owner** | Everything above, plus the monitoring report, the stop rules, the rollback decision and the stage go criteria | 2 hours with the model owner | Take part in the rollback test |
| **IT support** | Scoring job, extract checks, switching to rules-only, access | 2 hours | Perform the rollback test |

**Clerk sign-off test.** The test is 20 practice invoices, built so that a careful clerk overrules the model on some of them. The practice lab's test mode (artifact 12, version 11) is the template.

| Measure | Pass mark **[Judgment]** |
|---|---|
| Decisions right | 18 of 20 or more |
| Correct overrules where the model was wrong | All |
| Median time per decision | 20 seconds or more, so the evidence was actually checked |

A clerk who fails retrains with the AP lead before working the live queue.

**The key training message:** the model makes the same call as the rules on most invoices. The clerk's value is in the cases where it shouldn't, such as goods that have since arrived, a duplicate that is genuine, or a price gap within policy.

## Open questions for the sponsor

1. Who are the model owner, AP process owner, IT support contact and data owner?
2. Are the stage lengths (4 weeks shadow, 6 weeks pilot) long enough to include a month-end and a quarter-end?
3. If scoring fails before a payment run, does the run proceed on the rules? (Also open in artifact 09.)
4. Should "dollars at risk" include price gaps within the 2% allowed? This is open with the Finance Controller since clerk app version 9, and it changes how the queue is sorted.
5. Does the sign-off test pass mark of 18 of 20, at 20 seconds or more per decision, suit your AP team?
