# AI Risk Register

**For:** the sponsor and the risk owners
**Methodology:** CPMAI, all phases, with NIST AI RMF 1.0 functions
**Date:** 2026-12-20
**Status:** **Draft.** The sponsor approved the go-live limit of 15 on 2026-12-20 (practice role). Claude proposed every score. The sponsor accepted the second review's changes the same day and asked for no others. No owner has accepted a risk
**Related:** [NIST audit](11-nist-audit.md) | [System and owner register](24-system-and-owner-register.md) | [Incident runbook](16-incident-runbook.md)

> **Practice case.** The company is fictional, the invoice data is synthetic, and nothing is live.

**In one sentence:** the biggest risks are legal, people and controls, not the model's accuracy.

## How to read the scores

- **Scored as if we went live today,** with only the controls that exist now. Today's actual exposure is low, because nothing is live.
- **Score = likelihood x impact.** All scores are **[Judgment]**.
- **Likelihood:** 1 = rare, 3 = possible, 5 = almost certain.
- **Impact:** 1 = minor, 3 = rework or a supplier dispute, 5 = large loss, fraud or a legal breach.
- **Go-live limit [Approved 2026-12-20]:** a score of 15 or more blocks go-live. On the current scores, that is risks 1 to 7 and 11.
- **Lower bands [Proposed]:** 8 to 14 needs a plan and an owner. 1 to 7 is watched.

## The register

Sorted by score. Numbers stay with a risk for good, so a removed number is not reused.

| # | Risk | NIST function | Likelihood (1–5) | Impact (1–5) | Score | Owner (role) | Mitigation | Status |
|---|---|---|---|---|---|---|---|---|
| 6 | **Privacy or legal breach.** No one has decided which laws apply, and no retention period is set | Govern (1.1) | 4 | 5 | **20** | Legal counsel | Counsel's note and an approved privacy assessment before any real extract ([checklist](20-compliance-checklist-track-3.md)) | **Open.** 0 of 15 items met |
| 1 | **Agent misuse.** Someone gets round the approval step and sends a false credit request. An invented login was accepted on 2026-12-20 | Manage (4.1) | 4 | 4 | **16** | Controller | Approver list, protected log, locked code, address from the vendor master ([rules](18-agent-rules.md)) | **Open.** Approved as a design, not built |
| 2 | **Clerks rubber-stamp or wrongly release.** One untrained reviewer got 8 of 20 right and released 7 that should have stayed on hold | Govern (2.2) | 4 | 4 | **16** | AP process owner | Training, a sign-off test, planted errors, time to check | **Open.** Designed, no trained clerk tested |
| 3 | **Drift or a data change.** When freight was mixed into the price, invoices held rose from 18.1% to 36.0% | Measure (2.4) | 4 | 4 | **16** | Model owner | Nightly checks, freight as its own field, fix data before retraining ([plan](09-monitoring-and-retraining-plan.md)) | **Partly controlled.** The monitor caught it in practice, but is not scheduled |
| 4 | **Results do not hold on real invoices.** Every test used data we made up | Measure (2.5) | 4 | 4 | **16** | Project manager | One month of real invoices, then 4 weeks of shadow running | **Open.** Waits on risk 6 |
| 5 | **Nobody acts in time.** No real person is named to own alerts, confirm tests or stop the agent | Govern (2.1) | 4 | 4 | **16** | Sponsor | Named people and back-ups who accept in writing | **Open.** Roles listed, no names |
| 7 | **The fallback fails too.** The match rules had 273 false alarms on the freight data, against the model's 221 | Manage (2.4) | 4 | 4 | **16** | AP process owner | Check the rules before switching, Card E, a timed switch test ([runbook](16-incident-runbook.md)) | **Partly controlled.** Check built, switch never tested |
| 11 | **It costs more than it saves.** The model matches the free rules and would lose about $15,000 a year (estimate) | Map (3.2) | 5 | 3 | **15** | Controller | Confirm a real loss the rules cannot fix before any spending ([gate](08-phase-5-evaluation-gate.md)) | **Open.** One of the reasons for the no-go |
| 8 | **Bias by supplier size.** Our tests found it against **large** honest suppliers, not small ones: 15.0% wrongly listed, against 1.5% of small | Measure (2.11) | 4 | 3 | **12** | Sponsor | A fairness limit by size, and a contract check before any contact ([model card](14-model-card-window-20-report.md)) | **Partly controlled.** Measured, no limit set |
| 10 | **Leakage.** Adding a field filled in after investigation scored 100% in testing, then would have missed all 175 problems in live use | Measure (2.1) | 2 | 4 | **8** | Model owner | Use only facts known on the day, plus sealed tests | **Controlled in the lab.** Recheck on any real extract |

## Second review by Claude (2026-12-20)

**Accepted by the sponsor on 2026-12-20 (practice role).** Rows not listed here were checked and left as they were.

| # | Change | Why |
|---|---|---|
| 1 | Impact 5 to 4 (score 20 to 16) | The agent cannot pay anyone or release a hold. The harm is a false request, or prices sent to the wrong person |
| 1 | Owner: IT support to Controller | The Controller owns the approver list and limits, and is outside both AP and IT. IT still builds the controls |
| 6 | Likelihood 3 to 4 (15 to 20) | Nobody has been told what is recorded, and 0 of 15 items are met. Going live like that would probably break a rule somewhere |
| 7 | Likelihood 3 to 4, impact 5 to 4 (15 to 16) | The model and the rules read the same data, so they tend to fail together. The harm seen was needless holds and late payments, not fraud |
| 9 | **Removed:** poor label quality (was 12) | It belongs to the hold triage model, closed at Phase II. Nothing here uses those labels. **Bring it back** if that case reopens or a model is trained on clerk decisions |
| 11 | **Added:** it costs more than it saves | The first list covered harm and missed value, although it was a main reason for the no-go |

**No risk dropped below 15 in this review.**

## Where I am least sure

1. **Risk 8, bias.** On real data, small suppliers could still be the ones harmed. A held payment may hurt them more, because they have less cash to wait with. Is an impact of 3 too low?
2. **Risk 1, likelihood 4.** The step is easy to bypass, but few people would have access. At 3 it would score 12 and stop blocking go-live.
3. **Risk 11, impact 3.** A loss of $15,000 a year is small, but the $50,000 build cost comes on top (both estimates).

**Left out:** clerks feeling watched, outside AI providers, and the agent's unsaved attack tests. The [audit](11-nist-audit.md) and [privacy assessment](19-privacy-impact-assessment-track-3.md) cover them.

## Decision record

| Line | Detail |
|---|---|
| **Decision and date** | A risk scoring 15 or more blocks go-live, 2026-12-20 |
| **Who decided** | Sponsor (practice role). Typed approval, recorded by Claude on the sponsor's instruction |
| **Data version** | Not needed. This is a policy decision |
| **Evidence** | This register |

**Lowering a score to get under 15** needs evidence that the mitigation works, and the sponsor's agreement **[Proposed]**.

## Review

| Reviewer | Scores changed | Date |
|---|---|---|
| Sponsor (practice role) | Accepted the changes to risks 1, 6, 7, 9 and 11. Typed acceptance, recorded by Claude | 2026-12-20 |

**Keep it current:** review it monthly, at every gate and after any incident. Close a risk only with evidence that the mitigation works.
