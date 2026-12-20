# Handover Plan: From Project to Operational Support (Track 3)

**For:** the sponsor, the AP process owner and the IT operations manager
**Methodology:** CPMAI Phase VI, Model Operationalization (transition plan)
**Date:** 2026-12-20
**Status:** **Draft.** The sponsor approved the four decisions below on 2026-12-20 (practice role). The RACI and the proposed owners are not yet accepted, and nothing is approved for live use
**Related:** [Deployment and support plan](13-deployment-and-support-plan.md) | [Incident runbook](16-incident-runbook.md) | [Go-live checklist](17-go-live-checklist.md) | [Agent rules](18-agent-rules.md) | [Decision index](21-decision-and-sign-off-index.md)

> **Practice case.** The company is fictional and the data is synthetic. Owners are roles, not real people.

**Labels:** **[Proposed]** needs approval. **[Judgment]** is a placeholder to confirm. **[Gap]** means no existing document names an owner.

**In one sentence:** there is no live service to hand over yet, so this plan passes on the records now and sets out who must own what before anything goes live.

## Decisions made

| # | Decision | Answer |
|---|---|---|
| 1 | Hand over the project records now, and a service only after its own go decision | **Approved** |
| 2 | Fill the five ownership gaps in section 3 before any live use | **Approved** |
| 3 | Until someone is named to stop the agent, it runs only in working hours, started by a person, and never on a schedule | **Approved.** A rule for people; the agent does not enforce it |
| 4 | The sponsor and the Controller are two people | **Decided** |

- **Date:** 2026-12-20
- **Who decided:** the sponsor (practice role). Typed approval, recorded by Claude on the sponsor's instruction
- **Data version:** not needed. These are policy decisions
- **Evidence:** this plan, as drafted in commit `1c57265`

## 1. What is handed over, and when

| Item | State today | Handed over |
|---|---|---|
| **Project records:** decisions, gate memos, test evidence, lessons learned | Complete enough to pass on, with known gaps in the [index](21-decision-and-sign-off-index.md) | **Now** |
| **Supplier report (Window 20)** | No-go for weekly use. One run on past invoices is allowed once its five conditions are met | After that run, and only if a new gate approves regular use |
| **Invoice exception model and its monitor** | No model approved. 0 of 25 go-live items closed | At the pilot, if one is ever approved |
| **Invoice follow-up agent** | Practice only. Not connected to email or the ERP | After the conditions in its [rules](18-agent-rules.md), and a separate go/no-go |

**Until then, AP works as it does today,** with the Oracle match rules.

## 2. Who owns what: the RACI

**A** = accountable, one per task. **R** = does the work. **C** = consulted before. **I** = told after.

The AP process owner is the AP Manager. "AP team" is the AP lead, analysts and clerks. "IT" includes the Oracle Lead. "Legal" is the Data Protection Officer and legal counsel.

<!-- RACI START -->
| # | Task | Sponsor | Controller | AP process owner | AP team | IT | Model owner | Data owner | Procurement | Internal audit | Legal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | **Supplier report** | | | | | | | | | | |
| 1 | Deliver a complete extract, with freight as its own field | | | I | | R | C | **A** | | | |
| 2 | Run the report and set its cutoff | | C | **A/R** | I | | | | I | | |
| 3 | Check each listed supplier against the contract | | | **A** | R | | | | C | | |
| 4 | Contact a supplier about an overcharge | | | C | I | | | | **A/R** | | |
| 5 | Answer a supplier who asks or objects | | | C | | | | | **A/R** | | C |
| 6 | Confirm that savings are real | I | **A/R** | C | | | | | | | |
| | **Model and monitoring** | | | | | | | | | | |
| 7 | Decide flagged invoices | | | **A** | R | | | | | | |
| 8 | Act on job and data alerts | | | I | I | **A/R** | | C | | | |
| 9 | Act on model alerts: inputs, flag rate, overrides | | | I | C | I | **A/R** | C | | | |
| 10 | Check seeded invoices and the unflagged sample | | | **A** | R | R | I | | | | |
| 11 | Approve a retrain | | | **A** | | C | R | C | | | |
| 12 | Give notice before an AP policy change | | | **A/R** | I | I | C | I | | | |
| 13 | Lead the monthly review | I | | **A/R** | C | | R | | | | |
| | **Incidents** | | | | | | | | | | |
| 14 | Switch to the match rules | I | | **A** | I | R | C | I | | | |
| 15 | Decide whether a payment run is delayed | I | **A/R** | C | | | | | | | |
| 16 | Close an incident in writing | I | | **A/R** | C | C | C | C | | | |
| | **Invoice agent** | | | | | | | | | | |
| 17 | Approve each vendor email | | | **A** | R | | | | | | |
| 18 | Keep the approver list and dollar limits | | **A/R** | C | | I | | | | | |
| 19 | Confirm new or changed vendor addresses | | | I | | | | **A/R** | C | | |
| 20 | Release code changes, and protect the log | | | I | | **A/R** | C | | | | |
| 21 | Test approvers with wrong drafts each month | I | | I | | | | | | **A/R** | |
| | **People and compliance** | | | | | | | | | | |
| 22 | Train AP staff and sign them off | | | **A/R** | R | | C | | | | |
| 23 | Tell clerks what is recorded about them | | | **A/R** | I | | | | | | C |
| 24 | Review access each quarter | | | **A** | | R | | | | | |
| 25 | Set how long logs are kept, and who reads them | | | C | | R | | **A** | | | C |
| 26 | Decide which laws apply | I | | | | | | | | | **A/R** |
| | **Governance** | | | | | | | | | | |
| 27 | Make each go/no-go decision | **A/R** | C | C | | C | C | C | | | C |
<!-- RACI END -->

Tasks 2, 3, 17, 23 and the AP team's share of 10 and 22 combine rows from several documents, so the AP process owner should confirm them.

### Is any role overloaded?

**Yes: the AP process owner.** They are accountable for **13 of the 27 tasks**. The next highest are the Controller and the data owner, with 3 each.

This counts tasks, not hours. Nobody has estimated the hours, and that is needed before the AP process owner accepts.

| To reduce the load **[Proposed]** | Effect |
|---|---|
| Make the AP lead accountable for tasks 10 and 22 | Takes two tasks off the AP process owner, but the AP lead needs a back-up first |
| Let the AP lead run the monthly review (13) | The AP process owner attends and decides, but does not prepare it |
| **Keep** tasks 7, 11, 12 and 14 with the AP process owner | They decide what gets paid, or which controls are used |

## 3. Tasks with no owner

| # | Gap | Why it matters | Proposed owner **[Proposed]** |
|---|---|---|---|
| 1 | **Stopping the agent, above all after hours.** The agent rules ask who may stop it. [Card F](16-incident-runbook.md) was added to the runbook on 2026-12-20, but nobody is named yet | A faulty agent could keep working until morning | Anyone in AP or IT may stop it. IT on-call is accountable at night, and the AP process owner by day. Only the sponsor restarts it |
| 2 | **Confirming test results independently of the model owner** | The person who builds a model would be marking their own work | Internal audit, or a Finance analyst outside the project |
| 3 | **A back-up for the AP lead** | The AP lead handles first-line support and several alerts | A second AP lead. It cannot be the person already backing up the AP process owner, because no one may hold two roles |
| 4 | **Keeping the decision index after the project manager leaves** | 10 of the 33 decisions in the index already have no recorded decider | The sponsor's office |
| 5 | **Checking that fixes agreed at handover are finished** | Open items tend to be forgotten once the project team leaves | The IT operations manager, reporting to the sponsor monthly |

**Today's risk from gap 1 is low.** A person starts the agent by hand for one invoice at a time, so nothing runs overnight. The gap becomes serious the day someone puts it on a schedule.

**Two more points**
- **The sponsor and the Controller are two people** (decided 2026-12-20), so whoever funds the project does not also confirm its savings. Two older documents treated them as one and were corrected the same day. Neither person is named yet.
- **An owner is not the same as being ready.** The Controller owns the approver list, for example, but no list exists.

## 4. How the handover works

The same pattern as ERP hypercare. Lengths are **[Judgment]**.

| Stage | Who leads | What happens | Ends when |
|---|---|---|---|
| **1. Prepare** | Project manager | Real owners and back-ups are named and accept. Gaps in section 3 are closed | The sponsor has the signed list |
| **2. Learn** | Project team | Support staff watch the work, then do it while the project team watches | Each owner has done their task once without help |
| **3. Hypercare, 4 weeks** | Project team, with the new owners | A 15-minute daily check-in. The new owners act first, and the project team helps | The exit test below is passed |
| **4. Normal support** | AP process owner and IT | Service desk, monthly review, yearly rollback and restore tests | - |

### Hypercare exit test **[Judgment]**

All must be true. If not, hypercare is extended by two weeks at a time, with the sponsor's agreement.

- [ ] No open P1 or P2 incident
- [ ] Two payment runs in a row, and one month-end, without help from the project team
- [ ] One switch to the match rules and back, done by IT support in under 30 minutes
- [ ] One alert handled from start to written closure by the new owners
- [ ] Every open item has an owner and a date

## 5. What each owner receives

| Owner | Must be able to | Main documents |
|---|---|---|
| **AP process owner** | Order the switch to the rules, run Card E, close an incident | [Runbook](16-incident-runbook.md), [monitoring plan](09-monitoring-and-retraining-plan.md) |
| **AP team** | Read a flag, challenge it, report a wrong one | [Training section](13-deployment-and-support-plan.md#training-for-ap-staff), [review design](09-hitl-design-invoice-triage.md) |
| **IT** | Rerun the job, switch to the rules, restore the log, stop the agent | [Operational readiness](13-deployment-and-support-plan.md#operational-readiness-it-operations-review), [runbook](16-incident-runbook.md) |
| **Model owner** | Find the cause of a red alert, and say when **not** to retrain | [Monitoring plan](09-monitoring-and-retraining-plan.md), [change management](10-mlops-and-change-management.md) |
| **Data owner** | Explain a failed data check, and confirm an address change | [Data requirements](07-track-3-data-requirements.md), [agent rules](18-agent-rules.md) |
| **Procurement Manager** | Contact a supplier fairly, and answer an objection | [Model card](14-model-card-window-20-report.md), [privacy assessment](19-privacy-impact-assessment-track-3.md) |
| **Sponsor and Controller** | Know what is unproven, and what they alone decide | [Go-live checklist](17-go-live-checklist.md), [decision index](21-decision-and-sign-off-index.md) |

## 6. Main risks

| Risk | Response |
|---|---|
| The AP process owner accepts everything and has time for half of it | Estimate the hours first, then agree the moves in section 2 |
| People are named but never agreed | Each owner signs. A name on a chart does not count |
| Support learns only from documents | Each owner does the task once before the project team leaves |
| "Handed over" is heard as "approved to use" | Every handover note states the go/no-go status in its first line |

## Decisions needed

1. **Sponsor:** approve the three requests at the top. **Approved 2026-12-20.**
2. **AP process owner:** how many hours a week would the 13 tasks take, and which would you move?
3. **IT operations manager:** will IT on-call accept stopping the agent at night? Card F in the runbook assumes yes.
4. **Sponsor:** who confirms test results independently?
5. **Sponsor:** are the sponsor and the Controller the same person? **Decided 2026-12-20: two people.**

## Sign-off

| Role | Accepts | Name | Date |
|---|---|---|---|
| Sponsor | Plan and gaps | | |
| AP process owner | Their tasks | | |
| IT operations manager | Support, after hypercare | | |
