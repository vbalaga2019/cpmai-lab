# AI Risk Register

**For:** the sponsor and the risk owners
**Methodology:** CPMAI, all phases, with NIST AI RMF 1.0 functions
**Date:** 2026-12-20
**Status:** **Draft.** The sponsor approved the go-live limit of 15 on 2026-12-20 (practice role). Claude proposed every score, and they are not yet confirmed. No owner has accepted a risk
**Related:** [NIST audit](11-nist-audit.md) | [System and owner register](24-system-and-owner-register.md) | [Incident runbook](16-incident-runbook.md)

> **Practice case.** The company is fictional, the invoice data is synthetic, and nothing is live.

**In one sentence:** the biggest risks are people and controls, not the model's accuracy.

## How to read the scores

- **Scored as if we went live today,** with only the controls that exist now. Today's actual exposure is low, because nothing is live.
- **Score = likelihood x impact.** All scores are **[Judgment]**.
- **Likelihood:** 1 = rare, 3 = possible, 5 = almost certain.
- **Impact:** 1 = minor, 3 = rework or a supplier dispute, 5 = large loss, fraud or a legal breach.
- **Go-live limit [Approved 2026-12-20]:** a score of 15 or more blocks go-live. On the proposed scores, that is risks 1 to 7.
- **Lower bands [Proposed]:** 8 to 14 needs a plan and an owner. 1 to 7 is watched.

## The register

| # | Risk | NIST function | Likelihood (1–5) | Impact (1–5) | Score | Owner (role) | Mitigation | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | **Agent misuse.** Someone gets round the approval step and sends a false credit request. An invented login was accepted on 2026-12-20 | Manage (4.1) | 4 | 5 | **20** | IT support | Approver list, protected log, locked code, address from the vendor master ([rules](18-agent-rules.md)) | **Open.** Approved as a design, not built |
| 2 | **Clerks rubber-stamp or wrongly release.** One untrained reviewer got 8 of 20 right and released 7 that should have stayed on hold | Govern (2.2) | 4 | 4 | **16** | AP process owner | Training, a sign-off test, planted errors, time to check | **Open.** Designed, no trained clerk tested |
| 3 | **Drift or a data change.** When freight was mixed into the price, invoices held rose from 18.1% to 36.0% | Measure (2.4) | 4 | 4 | **16** | Model owner | Nightly checks, freight as its own field, fix data before retraining ([plan](09-monitoring-and-retraining-plan.md)) | **Partly controlled.** The monitor caught it in practice, but is not scheduled |
| 4 | **Results do not hold on real invoices.** Every test used data we made up | Measure (2.5) | 4 | 4 | **16** | Project manager | One month of real invoices, then 4 weeks of shadow running | **Open.** Waits on risk 6 |
| 5 | **Nobody acts in time.** No real person is named to own alerts, confirm tests or stop the agent | Govern (2.1) | 4 | 4 | **16** | Sponsor | Named people and back-ups who accept in writing | **Open.** Roles listed, no names |
| 6 | **Privacy or legal breach.** No one has decided which laws apply, and no retention period is set | Govern (1.1) | 3 | 5 | **15** | Legal counsel | Counsel's note and an approved privacy assessment before any real extract ([checklist](20-compliance-checklist-track-3.md)) | **Open.** 0 of 15 items met |
| 7 | **The fallback fails too.** The match rules had 273 false alarms on the freight data, against the model's 221 | Manage (2.4) | 3 | 5 | **15** | AP process owner | Check the rules before switching, Card E, a timed switch test ([runbook](16-incident-runbook.md)) | **Partly controlled.** Check built, switch never tested |
| 8 | **Bias by supplier size.** Our tests found it against **large** honest suppliers, not small ones: 15.0% wrongly listed, against 1.5% of small | Measure (2.11) | 4 | 3 | **12** | Sponsor | A fairness limit by size, and a contract check before any contact ([model card](14-model-card-window-20-report.md)) | **Partly controlled.** Measured, no limit set |
| 9 | **Poor label quality.** The stand-in label was wrong on 87 of 336 holds, and hand labels matched the key on 27 of 50 | Map (2.3) | 4 | 3 | **12** | Data owner | Log each chase, use two labelers, apply written rules | **Open.** This closed the triage model at Phase II |
| 10 | **Leakage.** Adding a field filled in after investigation scored 100% in testing, then would have missed all 175 problems in live use | Measure (2.1) | 2 | 4 | **8** | Model owner | Use only facts known on the day, plus sealed tests | **Controlled in the lab.** Recheck on any real extract |

## Where I am least sure

1. **Risk 8, bias.** On real data, small suppliers could still be the ones harmed. A held payment may hurt them more, because they have less cash to wait with. Is an impact of 3 too low?
2. **Risk 1, likelihood 4.** The step is easy to bypass, but few people would have access. Would you score it 3?
3. **Risk 3, likelihood 4.** Billing changes are common in ERP programs. You know better than the practice data how common.

**Left out of the top 10:** clerks feeling watched, outside AI providers, and the agent's unsaved attack tests. The [audit](11-nist-audit.md) and [privacy assessment](19-privacy-impact-assessment-track-3.md) cover them.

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
| Sponsor | | |

**Keep it current:** review it monthly, at every gate and after any incident. Close a risk only with evidence that the mitigation works.
