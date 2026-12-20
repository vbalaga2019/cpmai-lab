# Register of Systems and Artifact Owners

**For:** the sponsor, Internal Audit, and whoever takes over the project
**Methodology:** CPMAI, all phases, governance
**Date:** 2026-12-20
**Status:** **Draft.** Owners are roles **[Proposed]**. No real person has been named or has accepted
**Related:** [Handover plan](22-handover-plan.md) | [NIST audit](11-nist-audit.md) | [Decision index](21-decision-and-sign-off-index.md)

**In one sentence:** every system and document now has one owning role, but a role is not an owner until a named person accepts it.

**Today, the repository owner is responsible for everything here,** because one person plays every role. The tables show who would own each item in a real project.

**What an owner does:** keeps the item correct, approves changes to it, and answers questions about it.

## 1. Systems

| System | Is it AI? | Status | Owner | Legal tier (to confirm) | Use and limits | How to stop it |
|---|---|---|---|---|---|---|
| **Match rules** (`notebooks/ap_match.py`) | No | Practice copy of the rules AP uses today | AP process owner | Outside the AI Act | 2% price limit | Not applicable: it is the fallback |
| **Invoice classifier v0.1** (`models/`) | Yes | **No-go,** not running | Model owner | Minimal risk | [Model card](23-model-card-classifier-v0.1.md) | [Runbook](16-incident-runbook.md), Card D |
| **Window 20 supplier report** (`notebooks/29_window_test.py`) | No, a counting rule | **No-go for weekly use** | AP process owner | Outside the AI Act | [Model card](14-model-card-window-20-report.md) | Do not run it |
| **Invoice follow-up agent** (`agent/`) | No, fixed rules and templates | **Practice only,** started by hand | AP process owner; IT support for the code | Outside the AI Act | [Agent rules](18-agent-rules.md) | [Runbook](16-incident-runbook.md), Card F |
| **Clerk review app** (`app/`) | No, it shows the classifier's output | Practice prototype | AP process owner | Follows the classifier | [App notes](12-clerk-review-app.md) | Close it |
| **Model monitor** (`notebooks/10_monitor.py`) | No | Practice only, not scheduled | Model owner | Outside the AI Act | [Monitoring plan](09-monitoring-and-retraining-plan.md) | Do not run it |
| **Logistic regression and decision tree** (`notebooks/models/`) | Yes | Superseded Day 5 trials | Model owner | Minimal risk | None. Do not use them | Not running |

**Not in the list:** the AI assistant was a no-go before anything was built, and the Track 3 practice model was stopped. Claude was also tested as a classifier on synthetic invoices; it is not part of any process.

## 2. Documents in `pm-artifacts/`

| Owner | Documents |
|---|---|
| **Sponsor** | [phase-1-go-no-go](phase-1-go-no-go.md), [01-go-no-go](01-go-no-go.md), [05-build-buy-prompt-decision](05-build-buy-prompt-decision.md), [05-build-buy-prompt-memo](05-build-buy-prompt-memo.md), [06-phase-1-assistant-go-no-go](06-phase-1-assistant-go-no-go.md), [07-track-3-scope-statement](07-track-3-scope-statement.md), [07-track-3-phase-1-2-gates](07-track-3-phase-1-2-gates.md), [08-phase-5-evaluation-gate](08-phase-5-evaluation-gate.md), [17-go-live-checklist](17-go-live-checklist.md), [21-decision-and-sign-off-index](21-decision-and-sign-off-index.md) |
| **Controller** | [02-baseline](02-baseline.md), [02-roi-and-iteration-plan](02-roi-and-iteration-plan.md) |
| **AP process owner** | [09-hitl-design-invoice-triage](09-hitl-design-invoice-triage.md), [11-clerk-screen-design](11-clerk-screen-design.md), [12-clerk-review-app](12-clerk-review-app.md), [14-model-card-window-20-report](14-model-card-window-20-report.md), [15-pilot-design-window-20-report](15-pilot-design-window-20-report.md), [16-incident-runbook](16-incident-runbook.md), [18-agent-rules](18-agent-rules.md), [26-ap-clerk-adoption-plan](26-ap-clerk-adoption-plan.md) |
| **Model owner** | [04-feature-list-and-readiness-gate](04-feature-list-and-readiness-gate.md), [09-monitoring-and-retraining-plan](09-monitoring-and-retraining-plan.md), [10-mlops-and-change-management](10-mlops-and-change-management.md), [23-model-card-classifier-v0.1](23-model-card-classifier-v0.1.md) |
| **Data owner** | [03-data-inventory-and-labeling-plan](03-data-inventory-and-labeling-plan.md), [03-phase-2-data-feasibility](03-phase-2-data-feasibility.md), [07-track-3-data-requirements](07-track-3-data-requirements.md) |
| **IT support** | [07-track-3-solution-sketch](07-track-3-solution-sketch.md), [13-deployment-and-support-plan](13-deployment-and-support-plan.md) |
| **Data Protection Officer** | [06-ai-assistant-risks-and-controls](06-ai-assistant-risks-and-controls.md), [19-privacy-impact-assessment-track-3](19-privacy-impact-assessment-track-3.md), [20-compliance-checklist-track-3](20-compliance-checklist-track-3.md) (with legal counsel) |
| **Internal Audit** | [11-nist-audit](11-nist-audit.md) |
| **Project manager,** until handover | [07-track-3-team-and-skills-plan](07-track-3-team-and-skills-plan.md), [11-risk-register](11-risk-register.md), [22-handover-plan](22-handover-plan.md), [24-system-and-owner-register](24-system-and-owner-register.md), [25-sponsor-deck-outline](25-sponsor-deck-outline.md), [25-sponsor-deck](25-sponsor-deck.pdf), [linkedin-post-1](linkedin-post-1.md) |

Images belong to the owner of the document that shows them.

## 3. Data and records

| Item | Owner | Note |
|---|---|---|
| Synthetic invoice data in `data/` | Data owner | Fictional suppliers |
| Sealed test batches: `data/sealed/`, `data/day8_sealed/` | Internal Audit | Both are used. The people who build must not own them |
| `data/clerk_test20_decisions.csv` | Repository owner | A real person's decisions and times. Decide before the repository is made public |
| `data/monitor_runs/` | Model owner | Should move to storage the model owner cannot edit |
| `agent/audit_log.csv`, `agent/outbox/` | IT support | Never edit or delete. Not yet protected |
| Analysis scripts in `notebooks/` | Model owner | - |
| `LEARNINGS.md`, `STUDY-PLAN.md`, `README.md` | Repository owner | Study records, not controlled documents |

## 4. Acceptance

A row counts as owned only when it is filled in by the person named.

| Role | Name | Back-up | Accepted on |
|---|---|---|---|
| Sponsor | | | |
| Controller | | | |
| AP process owner | | | |
| Model owner | | | |
| Data owner | | | |
| IT support | | | |
| Data Protection Officer | | | |
| Internal Audit | | | |
| Project manager | | | |

## 5. Keeping it current

- **Add a row before** a new system is first run, or a new document is committed.
- **Review it at every gate,** and when an owner changes jobs.
- **A change of use** means checking the legal tier again.
- **The register needs an owner after handover.** The [handover plan](22-handover-plan.md) proposes the sponsor's office for the decision index; the same choice would suit this **[Proposed]**.
