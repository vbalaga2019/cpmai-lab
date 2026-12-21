# Audit Against the NIST AI Risk Management Framework

**For:** the sponsor and Internal Audit
**Methodology:** NIST AI RMF 1.0, all 72 items (subcategories) in its four functions
**Date:** 2026-12-20, covering the repository at commit `2685a5f`
**Status:** **Draft self-assessment.** Claude rated the items, after helping to build much of the work. Someone independent should repeat it
**Related:** [Go-live checklist](17-go-live-checklist.md) | [Compliance checklist](20-compliance-checklist-track-3.md) | [Handover plan](22-handover-plan.md)

> **Practice case.** The company is fictional, the invoice data is synthetic, and nothing is live. NIST's framework is voluntary. This is not a certification or legal advice.

**In one sentence:** the analysis is strong, but ownership and working controls are weak, and the agent's approval step is the most serious gap.

## 1. Result

| Function | Items | Working | On paper | Missing | **Not working** |
|---|---|---|---|---|---|
| **Govern:** who is accountable, and by what rules | 19 | 5 | 12 | 2 | **74%** |
| **Measure:** how big the risk is, and how we know | 22 | 7 | 13 | 2 | **68%** |
| **Manage:** what we do about it | 13 | 5 | 8 | 0 | **62%** |
| **Map:** what it is for, and who it could affect | 18 | 10 | 8 | 0 | **44%** |
| **All** | **72** | **27** | **41** | **4** | **63%** |

- **Working:** evidence that it was done or tested in the lab, even on practice data.
- **On paper:** written, designed or partly done, with no evidence that it works.
- **Missing:** nothing found.

**What this means for a go decision:** nothing here supports live use. That matches the sponsor's existing no-go decisions.

## 2. Gaps ranked by risk

**Risk if live** combines how bad the harm could be with how likely it is **[Judgment]**. **Today** is lower because nothing is live. Owners are proposed roles.

| # | Gap | NIST items | Risk if live | Today | What would close it | Owner |
|---|---|---|---|---|---|---|
| 1 | **The agent's approval step can be bypassed.** Anyone can approve, the log can be edited, and an address can be changed after approval | Govern 2.1, Manage 4.1 | **High** | Low | Build and test the changes in section 4 of the [agent rules](18-agent-rules.md), and the code bypass control | IT support, Controller, data owner |
| 2 | **The human check is unproven.** One untrained reviewer got 8 of 20 right and wrongly released 7 invoices. No trained clerk has been tested | Govern 2.2, Map 3.4, Measure 2.2 | **High** | Low | Two or three trained clerks pass the sign-off test | AP process owner |
| 3 | **Nothing has been tested on real invoices** | Measure 2.3, 2.5 | **High** | Low | One month of real invoices, after gap 5 is closed | Project manager |
| 4 | **No real owners.** Nobody is named to confirm tests independently or to stop the agent | Govern 2.1, Measure 1.3, Manage 2.4 | **High** | Medium | Named people accept in writing | Sponsor |
| 5 | **Nobody has decided which laws apply.** 0 of 15 compliance items are met, and no retention period is set | Govern 1.1 | **High** | Low | Counsel's signed note, before any real data is used | Legal counsel |
| 6 | **The safety net is untested.** Switching to the rules, restoring the log and scheduled monitoring have never been run | Measure 2.4, 2.6, Manage 2.4, 4.1 | **High** | Low | A timed switch and restore in TEST and PROD | IT support |
| 7 | **No stated risk tolerance.** There are separate limits, such as $10,000 and 5 points, but no statement of how much risk is acceptable overall | Govern 1.3, Map 1.5 | Medium | Medium | One page, signed by the sponsor | Sponsor |
| 8 | **The people affected have no voice.** Clerks and suppliers have not been consulted, and a supplier has no way to object | Govern 5.1, Map 5.2, Measure 3.3 | Medium | Low | A named contact, a clerk notice and one test objection | Procurement, AP process owner |
| 9 | **Large honest suppliers are wrongly listed more often,** 15.0% in the five later batches, and no fairness limit is set | Manage 1.4 | Medium | Low | The sponsor sets a limit, or accepts the risk in writing | Sponsor |
| 10 | **The agent's attack tests cannot be repeated.** LEARNINGS reports 28 cases, but no script for them is saved | Measure 2.7 | Medium | Medium | A saved test script, run after every change | Model owner |
| 11 | **Decision records have holes.** 10 of 32 have no decider, and 15 of the 17 that used data do not name the exact version | Govern 1.5, Measure 3.1 | Medium | Medium | Late confirmations, dated when given, and the four-line rule for new decisions | Sponsor |
| 12 | **One person plays every role,** so challenge comes only from role play | Govern 3.1, Measure 4.1, 4.2 | Medium | Medium | One review by a real AP manager or auditor | Sponsor |
| 13 | **A real person's test decisions and times are in the repository** | Govern 1.1 | Medium, if made public | Low, it is private | Decide before making it public. Deleting the file does not clear the history | Repository owner |
| 14 | **Controls for outside AI providers are only a draft** | Govern 6, Map 4, Manage 3 | Medium | Low, none is in use | A contract review before any language model is added | Data Protection Officer |
| 15 | **No single, maintained list of AI systems.** The README leaves out the agent and the clerk app | Govern 1.6 | Low | Low | One table with owner, status and legal tier | Project manager |
| 16 | **Environmental impact has not been considered** | Measure 2.12 | Low | Low | A one-line statement; these models are very small | Model owner |

**Where to start:** gaps 4 and 7 need no software, and most of the others wait on them. Gap 10 can be closed inside the lab.

**Gaps 1 to 6 should block any live use.**

### Progress since the audit (2026-12-20)

The scores in section 1 are the baseline and have not been changed.

| Gap | Status | What was done | What is still needed |
|---|---|---|---|
| 1 to 3: approval bypass, human check, real invoices | **Open** | Nothing. Documents cannot close them | Code and IT controls, trained clerks, real invoices |
| 4: no real owners | **Partly closed** | Every system and artifact has an owning role in the [register](24-system-and-owner-register.md) | Named people who accept |
| 6: untested safety net | **Partly closed** | Card F in the [runbook](16-incident-runbook.md) covers stopping the agent | A named person, a stop switch, and timed rehearsals |
| 15: no list of AI systems | **Closed** | The [register](24-system-and-owner-register.md) lists status, owner and likely legal tier. The README now lists the agent and the app | Keep it current |

**Also found and fixed:** classifier v0.1 had no model card. It now has [one](23-model-card-classifier-v0.1.md).

## 3. Govern

**Evidence that exists**

| What | Files |
|---|---|
| Gates with real "no" decisions (1.4, 2.3) | [08-phase-5-evaluation-gate.md](08-phase-5-evaluation-gate.md), [07-track-3-phase-1-2-gates.md](07-track-3-phase-1-2-gates.md), [06-phase-1-assistant-go-no-go.md](06-phase-1-assistant-go-no-go.md) |
| Rules for what people and AI may each do (3.2) | [09-hitl-design-invoice-triage.md](09-hitl-design-invoice-triage.md), [18-agent-rules.md](18-agent-rules.md) |
| A habit of testing our own conclusions (4.1, 4.3) | [RULES.md](../data/sealed/RULES.md), [20_stress_the_verdict.py](../notebooks/20_stress_the_verdict.py), [LEARNINGS.md](../LEARNINGS.md) |
| Roles, legal review, training and retirement, **on paper** (1.1, 1.7, 2.1, 2.2) | [22-handover-plan.md](22-handover-plan.md), [20-compliance-checklist-track-3.md](20-compliance-checklist-track-3.md), [13-deployment-and-support-plan.md](13-deployment-and-support-plan.md) |

**Missing:** a process that sets the level of control by risk tolerance (1.3), and a diverse team (3.1).
**Only on paper:** 1.1, 1.2, 1.5, 1.6, 1.7, 2.1, 2.2, 4.2, 5.1, 5.2, 6.1, 6.2.

## 4. Map

**Evidence that exists**

| What | Files |
|---|---|
| Purpose, business value, scope and limits (1.3, 1.4, 3.3) | [phase-1-go-no-go.md](phase-1-go-no-go.md), [07-track-3-scope-statement.md](07-track-3-scope-statement.md) |
| What each system is, and what it cannot do (2.1, 2.2) | [14-model-card-window-20-report.md](14-model-card-window-20-report.md), [05-build-buy-prompt-decision.md](05-build-buy-prompt-decision.md) |
| Test design (2.3) | [21_seal_final_batch.py](../notebooks/21_seal_final_batch.py), [07-track-3-data-requirements.md](07-track-3-data-requirements.md) |
| Benefits and the cost of mistakes (3.1, 3.2) | [02-roi-and-iteration-plan.md](02-roi-and-iteration-plan.md), [08_evaluate.py](../notebooks/08_evaluate.py) |
| Human oversight, and harm to people (3.5, 5.1) | [09-hitl-design-invoice-triage.md](09-hitl-design-invoice-triage.md), [19-privacy-impact-assessment-track-3.md](19-privacy-impact-assessment-track-3.md), [06-ai-assistant-risks-and-controls.md](06-ai-assistant-risks-and-controls.md) |

**Missing entirely:** nothing.
**Only on paper:** 1.1 (the laws that apply are undecided), 1.2, 1.5, 1.6, 3.4, 4.1, 4.2, 5.2.

## 5. Measure

**Evidence that exists**

| What | Files |
|---|---|
| Tests on sealed data, with fingerprints (2.1) | [data/sealed/manifest.json](../data/sealed/manifest.json), [data/day8_sealed/manifest.json](../data/day8_sealed/manifest.json), [22_open_sealed_batch.py](../notebooks/22_open_sealed_batch.py), [33_open_day9_batch.py](../notebooks/33_open_day9_batch.py) |
| Chosen measures, and checks on the checks (1.1, 2.13) | [10_monitor.py](../notebooks/10_monitor.py), [06_test_the_checker.py](../notebooks/06_test_the_checker.py), [09_drift.py](../notebooks/09_drift.py) |
| Fairness by supplier size (2.11) | [26_vendor_fairness.py](../notebooks/26_vendor_fairness.py), [36_fairness_limit.py](../notebooks/36_fairness_limit.py) |
| Reasons for each result (2.9) | [38_explain_listings.py](../notebooks/38_explain_listings.py), [12-clerk-review-app.md](12-clerk-review-app.md) |
| Accountability and privacy risks (2.8, 2.10) | [21-decision-and-sign-off-index.md](21-decision-and-sign-off-index.md), [19-privacy-impact-assessment-track-3.md](19-privacy-impact-assessment-track-3.md) |

**Missing:** environmental impact (2.12), and improvement measured from field data (4.3).
**Only on paper:** 1.2, 1.3, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 3.1, 3.2, 3.3, 4.1, 4.2. For 2.7, results are written up, but the tests cannot be repeated.

## 6. Manage

**Evidence that exists**

| What | Files |
|---|---|
| Decisions on whether to proceed (1.1) | [08-phase-5-evaluation-gate.md](08-phase-5-evaluation-gate.md), [21-decision-and-sign-off-index.md](21-decision-and-sign-off-index.md) |
| Risks ranked, with planned responses (1.2, 1.3) | [18-agent-rules.md](18-agent-rules.md), [19-privacy-impact-assessment-track-3.md](19-privacy-impact-assessment-track-3.md) |
| Options without AI, tested first (2.1) | [03_rules_benchmark.py](../notebooks/03_rules_benchmark.py), [16_free_alternatives.py](../notebooks/16_free_alternatives.py) |
| A new problem found, traced and fixed, on practice data (2.3) | [35_freight_fix.py](../notebooks/35_freight_fix.py), [16-incident-runbook.md](16-incident-runbook.md) |
| Rollback, monitoring and support, **on paper** (2.2, 2.4, 4.1) | [13-deployment-and-support-plan.md](13-deployment-and-support-plan.md), [09-monitoring-and-retraining-plan.md](09-monitoring-and-retraining-plan.md), [10-mlops-and-change-management.md](10-mlops-and-change-management.md) |

**Missing entirely:** nothing.
**Only on paper:** 1.4, 2.2, 2.4, 3.1, 3.2, 4.1, 4.2, 4.3. The remaining risks are written down for privacy and the agent, but not for the whole system (1.4).

## 7. What was checked by running it

All runs were on a separate copy on 2026-12-20. The project's own logs were not touched.

| Check | Result |
|---|---|
| 10 sealed data files, the frozen rules and the frozen model against their fingerprints | **All 12 match** (data files after converting Windows line endings where needed) |
| 3 emails in `agent/outbox/` against the audit log | **All 3 match** |
| The monitor, run again | **Same result** as recorded: 18.1% to 36.0% flagged on next quarter, overall red |
| An invented login, `summer.intern`, approves a request | **Accepted.** Gap 1 is confirmed. The email was not sent, only because the vendor has no address |

## 8. Limits of this audit

- **The ratings are judgments.** Another reviewer could move several items between "Working" and "On paper". Two such changes in Manage would put it ahead of Govern, at 77%.
- **"Working" means in the lab.** It does not mean ready for production.
- **Not every script was rerun.** The other results were taken from the documents.
- **One rating changed during the audit.** Measure 2.7 was first rated "Working", then lowered when no saved attack tests were found.
- **Percentages treat all items as equal.** Use the ranking in section 2 to decide what to fix.

**Source:** [NIST AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/), read 2026-12-20.

## Decisions needed

1. **Sponsor:** agree that gaps 1 to 6 block any live use.
2. **Sponsor:** write the risk tolerance statement (gap 7).
3. **Sponsor:** who independently repeats this audit?
4. **Repository owner:** what happens to the clerk test file before the repository is made public (gap 13)?
