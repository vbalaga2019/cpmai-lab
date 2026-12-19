# Monitoring and Retraining Plan: Invoice Exception Model

**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-18
**Status:** Tests A, B and C, the quarterly review and nightly input checks approved by the sponsor on 2026-12-18 (practice role). Other limits are still to confirm. Changed after an internal audit review (role play). The sponsor approved those changes as a design on 2026-12-18. The match-rule check and the run record are built for practice; the rest are not. **Audit has not signed off.** **No model is live.** Classifier v0.1 was a no-go at the [Phase V gate](08-phase-5-evaluation-gate.md). This plan applies only if a model passes a new gate
**Related:** [Deployment and support plan](13-deployment-and-support-plan.md) | [MLOps and change management](10-mlops-and-change-management.md) | [Human-in-the-loop design](09-hitl-design-invoice-triage.md)

**Labels:** **[Approved]** was approved by the sponsor (practice role). **[Judgment]** is a placeholder to confirm. **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm.

**In one sentence:** an alert starts an investigation, not a retrain. Retraining needs a confirmed cause, and a retrained model must pass the same tests as a new one.

## 1. What is monitored, and how often

| Check | Question it answers | How often |
|---|---|---|
| **Job and data checks** | Did the extract arrive complete, and did scoring finish before the payment run? | Every night, before scoring |
| **Completeness** [Approved, not built] | Does the number and value of invoices scored equal what Oracle sent? | Every night |
| **Inputs** | Do the seven facts the model uses still look like the training data? | Every night, over the last 5 working days **[Approved]** |
| **Unknown vendors** | What share of invoices comes from vendors the model never saw? | Every night, over the last 5 working days **[Approved]** |
| **Flag rate** | Has the share of invoices held moved, up or down? | Weekly, over the last 5 working days |
| **Match-rule flag rate** [Approved, built for practice] | Is the fallback still healthy? | Weekly, over the last 5 working days |
| **Clerk overrides** | Are clerks releasing more of the model's flags? | Weekly |
| **Seeded test invoices** | Are known bad invoices being stopped? | Weekly |
| **Sample of unflagged invoices** | What is the model missing? | Monthly, 50 invoices |
| **Cost and workload** | Total cost of reviews and misses, for the model and for the match rules | Monthly |

The inputs, unknown vendors, both flag rates and overrides are built and tested in `notebooks/10_monitor.py`. Nothing schedules them yet. The other checks are designed, not built.

**"Override" means the clerk releases an invoice the model flagged** (Approve in the clerk app). Reject in the app agrees with the model.

## 2. Alert thresholds

| Check | Green | Amber | Red |
|---|---|---|---|
| **Job and data checks** | All pass, on time | Late, but done at least 2 hours before the payment-run cut-off | Any data check fails, or not done 2 hours before the cut-off |
| **Completeness** | Count and value agree | - | Any difference not explained before the payment run |
| **Inputs** (shift index, each fact) | 0.10 or less | Over 0.10 | Over 0.25 |
| **Unknown vendors** | 5% or less | Over 5% | **Over 10%** (set by the program manager) |
| **Flag rate** (points up or down) | 2.5 or less | Over 2.5 | **Over 5 [Approved]** |
| **Match-rule flag rate** (points up or down) | 2.5 or less | Over 2.5 | Over 5 |
| **Override rate** | Up by 3 points or less | Up by more than 3 points, or below 2% overall | Up by more than 10 points, or above 30% overall |
| **Seeded test invoices** | All stopped | - | Any released |
| **Unflagged sample** | No misses | 1 miss | 2 or more with the same cause **[Approved]** as a rollback review |
| **Cost and workload** | Within 10% of plan | Over 10% | Over 25%, or the model costs more than the match rules |

Limits without another label are **[Judgment]**. Confirm them during the 4 weeks of shadow running.

- **The shift index** measures how differently two sets of values are spread. 0 means identical.
- **Too little data is grey, not green.** The override check needs at least 30 decisions.
- **Below 2% overrides is a warning too.** It can mean clerks are accepting flags without checking them.

## 3. Who gets alerted, and who acts

**One person leads each alert.** The others are told, or help when asked. The leads were approved by the sponsor on 2026-12-18 (practice role).

| Check | Who leads | Amber: email | Red: service desk ticket and a call or message |
|---|---|---|---|
| Job, data and completeness checks | **IT support** | IT support | IT on-call; AP process owner told at once; data owner if a data check failed |
| Inputs, unknown vendors | **Model owner** | Model owner | Model owner and data owner; AP process owner told |
| Flag rate, model or match rules | **Model owner** | Model owner | Model owner and IT support; AP process owner told |
| Clerk overrides | **Model owner** | Model owner, AP lead | Model owner and AP process owner |
| Seeded invoices, unflagged sample | **AP lead** | AP lead, model owner | AP lead, AP process owner and model owner |
| Cost and workload | **AP process owner** | AP process owner | AP process owner, sponsor and Finance Controller |

Red alerts are **P2**. They become **P1** if a wrong payment could go out in the next run. Names and back-ups are in the [deployment plan](13-deployment-and-support-plan.md#raci).

**If a lead is away, their named back-up leads, with the same authority.** For the model owner, that is the back-up data scientist from the third-line support contract, not IT support or the AP lead. No one holds two roles. The AP lead has no named back-up yet (see [Decisions needed](#decisions-needed)).

## 4. What to do at each level

| Level | Response | Deadline **[Judgment]** | Who closes it |
|---|---|---|---|
| **Green** | Nothing. Keep the weekly report | - | - |
| **Amber** | The lead looks for a cause and writes one line. Amber on the same check two weeks running is treated as red | 5 working days | The lead |
| **Red** | The lead runs the steps below | First look: 1 working day. Cause: 5 working days | AP process owner |
| **Grey** | The lead finds out why the data is missing | 5 working days | The lead |

**Steps for a red alert**

1. **Find the cause (lead, with the data owner and AP process owner), in this order:** the data feed, releases and settings, AP policy and invoice mix, and only then the model.
2. **Look at 20 of the invoices behind the alert (lead and AP lead).** A dashboard shows that something moved; the invoices show why.
3. **Compare the two flag rates (model owner).** Only the model red: suspect the model, and the rules are a safe fallback. Both red: suspect the data or the business, and fix the source.
4. **Protect the next payment run (AP process owner).** If the cause is not clear in time, the AP process owner decides whether to switch to the match rules. Check first that the same fault is not hurting the rules.
5. **If the flag rate dropped (AP lead),** sample that week's unflagged invoices, starting with those not yet paid.
6. **Fix the cause (whoever owns it: data owner, IT support, AP process owner or model owner).** Section 5 says when that means retraining.
7. **Close it in writing (AP process owner):** cause, invoices affected, action, owner and a date to look again.

**Overdue alerts [Approved].** An amber past its deadline becomes red. A red past its deadline goes to the sponsor the next working day.

**A red check can be closed without changing the model.** If more invoices really are wrong, a higher flag rate is correct.

## 5. When to retrain

| Cause found | Response | Retrain? |
|---|---|---|
| Broken or changed data feed | Fix the feed | **No.** It would teach the model bad data |
| Out-of-date PO prices | Correct the POs | **No** |
| New vendors, with normal error rates | Accept the new mix; check them separately for 4 weeks | **No** |
| AP policy change | Relabel past cases under the new policy | **Yes,** before the policy's start date |
| Lasting change in invoices, with worse results confirmed | Build a candidate | **Yes** |
| The model misses a kind of problem it never learned | Keep the rule that catches it; consider a new design | **Only as a new model,** through the change board |

**All four must be true before retraining starts:**

1. The cause is known, and is not a data fault.
2. Worse results are confirmed by people checking invoices, or a policy change is dated.
3. There are enough newly labelled invoices, including at least 100 confirmed exceptions **[Judgment]**.
4. A newly sealed test batch is ready. A batch that has been opened cannot be used again.

**No automatic retraining.** A quarterly review **[Approved]** asks whether one is needed. It replaces the monthly retraining first suggested in [artifact 10](10-mlops-and-change-management.md).

### Who approves

| Step | Who |
|---|---|
| Ask for a retrain, with the cause and evidence | Model owner |
| Approve the work | AP process owner |
| Confirm the test results | Someone other than the model owner |
| Approve going live: same model type, same facts, threshold in range, all tests passed | AP process owner, as a pre-approved standard change; IT support raises the record |
| Approve going live: anything else, including any looser control | Change board, with the sponsor |

## 6. How a retrained model is tested

**The criteria are the [Day 7 acceptance criteria](08-phase-5-evaluation-gate.md#acceptance-criteria-and-results),** which the sponsor approved for any future model. They are fixed before testing starts.

| # | Day 7 criterion | Applied to a retrained model |
|---|---|---|
| 1 | Beats the rules on sealed data **(essential)** | Misses fewer exceptions **and** wrongly holds no more good invoices |
| 2 | Pays for itself **(essential)** | Net savings above $0 a year after running costs, with the rules given the same clean data |
| 3 | Catches enough problems | 99% of exceptions or more |
| 4 | Wastes little clerk time | 99% of holds are real problems, or more |
| 5 | Fair to small vendors | Their good invoices are not wrongly held more often than large vendors' |
| 6 | Holds up on messy invoices | Costs no more in mistakes than the rules |
| 7 | Works on real invoices **(essential)** | Beats the rules on one month of real invoices |

**Three more tests for replacing a model [Approved]**

| # | Test | Pass mark |
|---|---|---|
| A | **Beats the model it replaces** | No more misses and no more false alarms, on the same sealed batch |
| B | **Has not forgotten** | No worse than the current model on the earlier test set |
| C | **Has not loosened a control** | The smallest price gap it holds is no higher than the current model's, unless AP policy changed |

**Order of work:** lock the criteria, train on older invoices, test once on the newer sealed batch, run beside the current model for 4 weeks **[Judgment]** without clerks seeing it, then decide. Missing criterion 1, 2 or 7, or test C, is a no-go.

**After replacement,** keep the old model, its training data and its settings. The match rules stay the permanent fallback. Watch the new model daily for its first 4 weeks **[Judgment]**.

## 7. Worked example: the freight problem (Day 9, practice data)

**Alert.** Next quarter's batch was red on five checks. The flag rate rose from 18.1% to 36.0%. (The override result used a simulated clerk.)

**Cause.** The extract folded freight into the unit price, so 221 good invoices looked overpriced.

**Options tested** on 1,011 later invoices with 245 real exceptions. Every version caught all 245.

| Option | False alarms | Cost a year, before running cost **[Estimate]** |
|---|---|---|
| Do nothing | 114 | $182,437 |
| Retrain | 68 | $151,725 |
| **Send freight as its own field, no retraining** | **0** | **$106,324** |

**Would the retrained model have passed?** No:

| Test | Result | Pass? |
|---|---|---|
| 1. Beats the rules | Fewer false alarms (68 against 145), but not fewer misses: both missed 0. The batch was not sealed | **No** |
| 2. Pays for itself | Only while the rules also suffered from the freight fault. With clean data, the rules cost $106,324 | **No** |
| 3. Catches 99% | 245 of 245 | Yes |
| 4. 99% of holds are real | 245 of 313 (78%) | **No** |
| 5, 6, 7 and A | Fairness, messy and real invoices not tested. Better than v0.1, but not on a sealed batch | Not proven |
| B. Has not forgotten | Same result on the earlier test set | Yes |
| C. Has not loosened a control | Smallest price gap held rose from 2.4% to 3.1% | **No** |

**Decision (sponsor, practice role, 2026-12-18): no retraining. Fix the freight field first.** After the fix, two checks stayed red for good reasons: more real exceptions, and 20 new vendors.

## 8. Evidence, and control over this plan

Added after the internal audit review (role play, 2026-12-18). Approved by the sponsor as a design on 2026-12-18 (practice role). Only the run record is built, for practice: `10_monitor.py` saves one file per run in `data/monitor_runs/`.

**What is kept for every run**

| Record | Must show |
|---|---|
| **Run record** | Date and time, batch, number of invoices, model version, threshold, the limits in force, and the result of every check, **green ones included** |
| **Alert record** | When it was raised, who was told, who responded, cause, action, who closed it and when |
| **Sample record** | How the 50 invoices were drawn, who checked each one, the result and the supporting documents |
| **Retrain record** | Request, approval, criteria locked before the test, results, independent confirmation and the model versions before and after |
| **Change record** | Any change to a limit, a check or the monitor itself: old value, new value, reason and approver |

- **Records cannot be edited or deleted** by the model owner, the AP process owner or the clerks. Corrections are added, not overwritten.
- **Kept for the audit retention period.** The data owner must confirm how long that is.

**Who may change what**

| Change | Asks | Approves |
|---|---|---|
| A limit marked **[Approved]** | Model owner or AP process owner | Sponsor |
| Any other limit | Model owner | AP process owner |
| The monitor's code | Model owner | Someone independent, after its self-tests pass |

**No limit changes while an alert on that check is open.** Otherwise a red can be turned green by moving the line.

**Who checks the checkers**

| Control | Who | How often |
|---|---|---|
| Review 10 closed ambers, or all if fewer, for a real cause | AP lead | Monthly |
| Force one alert of each kind to fire, and trace it to closure | Someone independent of the model owner | Quarterly |
| Re-perform one week's checks from the saved data | Internal audit | Yearly |
| Report open, overdue and reopened alerts to the sponsor | AP process owner | Monthly |

## 9. What this plan cannot do

- **It cannot tell a worse model from a worse quarter.** Only a person checking invoices can.
- **It sees misses only through samples.** In the worked example, one $29,176 duplicate was never flagged, and no automatic check pointed to it.
- **Its limits are tested on one normal batch and one very different one.** Small changes may go unnoticed.

## Decisions needed

1. **Sponsor:** approve tests A, B and C, and a quarterly review in place of monthly retraining. **Approved 2026-12-18.**
2. **AP process owner:** confirm the amber and red limits marked **[Judgment]**, and the deadlines in section 4.
3. **Finance Controller:** confirm the cost limits, and the dollar value of each mistake.
4. **Sponsor:** who independently confirms test results, approves changes to the monitor and runs the quarterly alert test?
5. **Model owner:** should the flag rate be compared with recent weeks, the training data, or both? (Question 10 in the deployment plan.)
6. **Sponsor:** approve the changes made after the audit review. **Approved 2026-12-18.**
7. **Data owner:** how long are the records in section 8 kept?
8. **AP process owner:** who backs up the AP lead, who leads the seeded invoice and unflagged sample alerts? The deployment plan names no back-up for that role.

## 10. Internal audit review (role play, 2026-12-18)

**Opinion: not ready for sign-off.** The design is sound now that the changes below are approved (2026-12-18). Whether it works in practice cannot be tested, because nothing is live.

| # | Finding | Why it matters | Rating | Changed in this plan | Still needed |
|---|---|---|---|---|---|
| 1 | **The monitor leaves no evidence.** `10_monitor.py` prints to the screen and saves nothing | Nobody can prove a check ran, or what it showed | **High** | Section 8: run record, built for practice | Storage the model owner cannot edit. Owner: IT support |
| 2 | **Nothing proves every invoice was scored** | An invoice left out is never flagged and never sampled | **High** | Section 1: completeness check | Build it. Owner: IT support |
| 3 | **The fallback was not monitored.** In the freight test the match rules had 273 false alarms against the model's 221 | We could switch to rules that are failing too | **High** | Section 1: match-rule flag rate, built for practice | Run it on a schedule. Owner: IT support |
| 4 | **The model owner could close their own ambers,** with no review | Self-review | Medium | Section 8: monthly review by the AP lead | Approved. Show it working |
| 5 | **No control over changing a limit** | An alert could be silenced by moving its limit | **High** | Section 8: approvals, and no change while an alert is open | Approved. Show one change traced to its approval |
| 6 | **No consequence for a late response** | Deadlines without escalation are not a control | Medium | Section 4: overdue alerts | Approved. Show it working |
| 7 | **Most limits are judgments,** and the override result came from a simulated clerk | Limits may be too loose or too tight | Medium | Already labelled | Confirm during shadow running. Owner: AP process owner |
| 8 | **The independent reviewer is not named** | Three controls depend on this person | **High** | - | Name them. Owner: sponsor |

**What I need before signing off**

1. Findings 1, 2, 3, 5 and 8 closed.
2. Four weeks of saved run records from shadow running, with no missing days.
3. One alert traced from the trigger to closure, with evidence at each step.
4. One limit change traced to its approval.
5. A check of 10 unflagged sample invoices back to the PO, the receipt and the bill.

**What already works well:** limits and criteria are set before results are seen, sealed batches are used once, and each "no" is recorded with its reason.
