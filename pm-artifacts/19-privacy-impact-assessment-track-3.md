# Privacy Impact Assessment: Track 3

**For:** the Data Protection Officer, the sponsor and the AP Manager
**Methodology:** CPMAI, responsible AI and governance
**Date:** 2026-12-19
**Status:** **Draft.** The sponsor approved the clerk rule in section 4 on 2026-12-19 (practice role). Nothing else here is approved
**Related:** [Data requirements](07-track-3-data-requirements.md) | [Deployment plan](13-deployment-and-support-plan.md) | [Agent rules](18-agent-rules.md) | [Go-live checklist](17-go-live-checklist.md), item 9

> **Practice case.** The company is fictional and the invoice data is synthetic. This is not legal advice. The Data Protection Officer decides which laws apply and whether a formal assessment is required.

**Labels:** **[Proposed]** needs approval. **[Judgment]** is our rating, to confirm.

**In one sentence:** the supplier data is easy to limit; the bigger privacy risk is what the system records about the clerks who use it.

**Recommendation:** do not extract real data until the five conditions in section 6 are met.

## 1. What is covered

| Part | What it does | Can it affect a person? |
|---|---|---|
| Supplier report (Window 20) | Lists suppliers who repeatedly bill just over the PO price | Yes, when a supplier is a sole trader |
| Clerk screen and decision log | Shows flagged invoices and records each decision | Yes, every clerk who uses it |
| Invoice follow-up agent | Drafts vendor emails and logs who approved them | Yes, approvers and vendor contacts |

No part holds, blocks or changes a payment on its own. A person decides every time.

## 2. Personal data

| Whose | Data | Why it is needed | Left out |
|---|---|---|---|
| **Sole traders** | Supplier name and number, invoices, prices, being listed | To find repeated overcharges | Bank details, tax IDs, contact names, invoice images |
| **Clerks and approvers** | Name or login, each decision, reason, and time | Audit: who released what, and why | - |
| **Clerks, worked out from the log** | Override rate, seconds per decision, share of planted errors caught | To check that human review works | See section 4 |
| **Vendor contacts** (agent, not in the data yet) | Email address | To send an approved question | Phone numbers, personal addresses |

**Free text is the gap.** The "Other" reason is a sentence the clerk types, so it can hold anything, including remarks about a person.

## 3. Risks

| # | Risk | Who is harmed | Rating **[Judgment]** | Control | After the control |
|---|---|---|---|---|---|
| 1 | **Clerks are scored without being told.** They stop disagreeing with the model, and the human check fails | Clerks, and the company | **High** | The clerk rule in section 4 | Medium |
| 2 | **A listing is treated as guilt.** In the sealed test, 11 of 30 listed suppliers were honest **[Practice data]** | Suppliers, most of all sole traders | **High** | An analyst checks the contract before any contact. **[Proposed]** A wrong listing is removed, with the reason recorded | Medium |
| 3 | **Suppliers cannot ask or object.** No document says how they would be told, or who answers | Suppliers | **High** | **[Proposed]** One named contact, and a person's answer within 10 working days | Low |
| 4 | **The log is kept for ever, or read by too many people.** No period is set | Clerks | Medium | A retention period, a named list of readers, and a log of who read it | Low |
| 5 | **Data is copied outside the approved location** | Everyone above | Medium | Approved storage only; no copies on laptops or in email; access reviewed each quarter | Low |
| 6 | **The data is reused for something else,** such as performance reviews or rating suppliers | Clerks and suppliers | **High** | Uses listed in writing. A new use needs a new assessment | Medium |
| 7 | **Free text holds personal remarks** | Anyone named | Low | Short limit, a note on the screen, and a monthly spot check | Low |

## 4. The clerk rule (approved 2026-12-19, practice role)

**Our documents disagreed until this rule was approved.** The [labeling plan](03-data-inventory-and-labeling-plan.md) says to "measure holds, not people" and to tell the AP team before logging starts. Yet five measures looked at individual clerks. All four documents were changed on 2026-12-19:

| Measure as it was | Where | What it says now |
|---|---|---|
| Override rate by clerk | [Deployment plan](13-deployment-and-support-plan.md), monthly review | Report for the team and by risk band |
| Planted errors caught, by clerk | [Review design](09-hitl-design-invoice-triage.md), control 3 | Report for the team. Each clerk sees their own result |
| Review of a clerk's recent releases after an error | [Review design](09-hitl-design-invoice-triage.md) and [runbook](16-incident-runbook.md), Card C | Review releases **of that type by everyone** first. Look at one clerk only if the evidence points there |
| Each clerk's agreement with the rules | [Labeling plan](03-data-inventory-and-labeling-plan.md) | Keep for training before go-live, not afterwards |
| Time per decision | [Deployment plan](13-deployment-and-support-plan.md), monthly review | Report for the team only |

**The rule**

1. **Tell clerks first,** in plain words: what is recorded, why, who sees it, and for how long.
2. **Managers see team results.** In a team of fewer than 5, one person's results are easy to guess, so report by month and risk band, and show no rate based on fewer than 20 decisions.
3. **Individual results are for coaching only.** The clerk and the AP lead see them, and no one else.
4. **They are never used for pay, ranking or discipline.**
5. **One exception: suspected fraud.** The Controller and HR open a named case, and the access is logged.

**The log itself keeps names.** Audit needs to know who released a payment. The rule limits who sees results about a person, not the record.

**The cost of the rule:** a clerk who approves everything without looking is harder to spot. The team's planted-error rate is the warning sign, and coaching is the first response.

## 5. Is it necessary?

| Question | Answer |
|---|---|
| Could we do it with less data? | Already reduced: no bank details, tax IDs, contacts or images. Supplier size is used only to check fairness |
| Is there a way without AI? | Yes, and it is the one proposed. The supplier report is a counting rule, and the practice model was stopped |
| Does it decide about anyone on its own? | No |
| Is the benefit worth it? | **Not proven.** Weekly use is a no-go. Only one run on past invoices is allowed, once its own conditions are met |

## 6. Conditions before any real extract

| # | Condition | Owner | Status |
|---|---|---|---|
| 1 | The Data Protection Officer approves the field list and confirms which laws apply | Data Protection Officer | Open |
| 2 | Clerks are told, and the clerk rule is approved. Any works council or union is consulted where the law requires it | AP Manager, HR | **Partly.** Rule approved by the sponsor. Clerks, HR and the AP Manager not yet consulted |
| 3 | Retention periods and the list of readers are set | Data owner | Open |
| 4 | A contact and a process exist for suppliers who ask or object | Procurement Manager | Open |
| 5 | Sole traders are marked in the supplier list, so their rights can be met | Data owner | Open |

## 7. A finding about this repository

`data/clerk_test20_decisions.csv` is **not** synthetic in one respect. It holds the real decisions, times and time zone of the person who took the 20-invoice test, and [artifact 12](12-clerk-review-app.md) reports the score. There is no name in the file, but the repository shows whose project it is.

**Before making the repository public,** that person should decide whether to keep the file, remove the times, or take it out. Deleting a file does not remove it from the repository's history.

## Decisions needed

1. **Sponsor:** approve the clerk rule. **Approved 2026-12-19.** The AP Manager and HR still have to confirm it.
2. **Data Protection Officer:** which laws apply, and is a formal assessment required?
3. **Data owner:** how long is the decision log kept, and who may read it?
4. **Procurement Manager:** who answers a supplier who asks why they were listed?
5. **Repository owner:** what happens to the clerk test file before the repository is made public?
