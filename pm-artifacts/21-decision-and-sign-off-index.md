# Index of Decisions, Data Versions and Sign-offs

**For:** the sponsor, Internal Audit, and whoever takes over the project
**Methodology:** CPMAI, all phases, governance and handover
**Date:** 2026-12-19, covering December 7 to 19, up to commit `5ca876e`. Decisions 29 to 33 added 2026-12-20
**Status:** **Draft.** This index records what exists. It approves nothing, and missing sign-offs were left blank
**Related:** [Compliance checklist](20-compliance-checklist-track-3.md) | [Go-live checklist](17-go-live-checklist.md) | [Monitoring plan](09-monitoring-and-retraining-plan.md)

> **Practice case.** The company is fictional and the data is synthetic. "Sponsor" means one person playing that role. There are no real signatures.

> **Commit IDs changed on 2026-12-20.** The author's email was replaced in every past commit for privacy, which gave each commit a new ID. All 239 were compared: files, dates and descriptions are the same. The IDs cited here, in `data/sealed/RULES.md`, `data/day8_sealed/opened.json` and in the other documents were updated to match. No test was rerun, and no rule or result changed.

**In one sentence:** 15 of the 17 decisions that relied on data do not say exactly which version, and 10 of all 33 do not say who decided.

## 1. What is missing

| What an auditor would ask | Missing in | Can it be recovered? |
|---|---|---|
| **Which data version?** | **15 of 17** decisions that relied on data | Mostly. Git and the scripts give a likely version for 13. Decisions 5 and 9 stay unclear |
| **Who decided?** | **10 of 33** | **No.** Only the sponsor can confirm or reject them now |
| **When?** | 3 of 33 | Roughly, from the commit date |

**The data version is missing most often. The missing sign-off matters more,** because nothing in the repo can replace it.

## 2. How to read the tables

| Data label | Meaning |
|---|---|
| **Fingerprint** | A code calculated from the file's contents is on record. Any change to the file changes the code |
| **Folder only** | The record names a folder, but not which version of it |
| **Words only** | The record describes the data, such as "903 synthetic holds" |
| **Not needed** | A policy, design or estimate that did not rest on a dataset |

**Likely version** was worked out on 2026-12-19 from the scripts and the Git history. It was not written down when the decision was made.

**Commit** is where the decision was recorded.

## 3. Tracks 1 and 2: hold triage, invoice checking and the AI assistant

| # | Decision | Date | Who decided | Data | Likely version | Record | Commit |
|---|---|---|---|---|---|---|---|
| 1 | Phase I: conditional go, $10,000 for Phase II, $50,000 held | 2026-12-07 | **Missing** | Not needed (assumptions) | - | [Phase I memo](phase-1-go-no-go.md) | `542cfd5` |
| 2 | No-go on building the triage model | **Missing** (commit: 12-08) | **Missing** | **Words only** | Main data files, `aedf1ae` | [Go/No-Go](01-go-no-go.md) | `3b988ab` |
| 3 | Approve Iterations 0 and 1, with no AI spend | **Missing** (commit: 12-09) | **Missing** | **Words only** | Main data files, `aedf1ae` | [ROI plan](02-roi-and-iteration-plan.md) | `52d1205` |
| 4 | Phase II: close the triage model case | 2026-12-09 | **Missing** | **Words only** | Main data files, `aedf1ae` | [Phase II gate](03-phase-2-data-feasibility.md) | `06fef32` |
| 5 | Phase III: real project back to Phase II, practice modeling only | 2026-12-11 | **Missing** | **Words only** | **Unclear.** `data/prepared/` was rebuilt (`c14e9c4`) between the first memo and its final wording | [Phase III gate](04-feature-list-and-readiness-gate.md) | `6e0d737`, final `1db8e07` |
| 6 | Phase IV: keep the match rules; do not build, buy or prompt | 2026-12-11 | **Missing** | **Folder only** | `data/new_batch/`, `2b4c96b` | [Decision memo](05-build-buy-prompt-decision.md), [one-page memo](05-build-buy-prompt-memo.md) | `2b4c96b`, `97dd69f` |
| 7 | AI assistant: no-go; fund the free tools | **Missing** (commit: 12-11) | **Missing** | **Words only** | `data/exception_work_steps.csv`, `a254212` (estimates) | [Assistant memo](06-phase-1-assistant-go-no-go.md) | `a254212` |
| 8 | Final sealed test: the rules stay | 2026-12-12 | **Missing** | **Fingerprint** | [`data/sealed/manifest.json`](../data/sealed/manifest.json), `a3861c4` | [Rules](../data/sealed/RULES.md), [result](../data/sealed/opened.json) | `e397c4d` |
| 9 | Model pilot rejected; price limit test approved with four conditions | 2026-12-17 | CFO (role play by Claude) | **Words only** | **Unclear.** Part of it was a quick calculation with no saved script | [LEARNINGS, Day 7](../LEARNINGS.md) only | `fc2162b` |
| 10 | Phase V: no-go for classifier v0.1, and criteria set for future models | 2026-12-17 | Sponsor | **Words only** | Criterion 1: `data/sealed/`, fingerprinted. Criteria 2 to 5: `data/new_batch/`, `2b4c96b` | [Phase V gate](08-phase-5-evaluation-gate.md) | `b8b8a71` |

## 4. Track 3: steady supplier overcharges

| # | Decision | Date | Who decided | Data | Likely version | Record | Commit |
|---|---|---|---|---|---|---|---|
| 11 | Dollar values: $200 a miss, $11.25 a false alarm | 2026-12-17 | Project lead ("accepted by me") | **Words only** | Main data files, `aedf1ae` | [LEARNINGS, Day 7](../LEARNINGS.md) only | `9fefe99` |
| 12 | Scope and success targets | 2026-12-17 | Sponsor | **Words only** | `data/harder_batch/`, `5d2d285` | [Scope](07-track-3-scope-statement.md) | `bfe9a7c` |
| 13 | Settings for the Day 8 data | 2026-12-17 | Sponsor | Not needed (it sets the data) | - | [Data requirements](07-track-3-data-requirements.md) | `4ad38fb` |
| 14 | Phases I and II: report go and conditional go; model as practice only | 2026-12-17 | Sponsor | **Words only** | `data/harder_batch/`, `5d2d285` | [Track 3 gates](07-track-3-phase-1-2-gates.md) | `4318fbf` |
| 15 | Report rule fixed at the last 20 bills | 2026-12-17 | **Missing.** A rule written beforehand chose it | **Folder only** | `data/day8_train/`, `d149078` | [Track 3 gates](07-track-3-phase-1-2-gates.md) | `5b360b1` |
| 16 | Practice model: one change allowed, then stopped | 2026-12-17 | Sponsor | **Folder only** | `data/day8_train/`, `d149078` | [Track 3 gates](07-track-3-phase-1-2-gates.md) | `6914b1f` |
| 17 | Phase V: no-go for weekly use of the report; one run on past invoices allowed, with conditions | 2026-12-18 | Sponsor | **Fingerprint** | [`data/day8_sealed/manifest.json`](../data/day8_sealed/manifest.json), `d149078` | [Track 3 gates](07-track-3-phase-1-2-gates.md), [result](../data/day8_sealed/opened.json) | `c7d99d9` |
| 18 | Pilot decision rules, and condition 8 (freight as its own field) | 2026-12-18 | Sponsor | **Words only** | `data/next_quarter/`, `490d334`. The 10 simulated batches were not saved, but their seeds (9001 to 9010) are in `notebooks/34_new_vendor_simulation.py` | [Pilot design](15-pilot-design-window-20-report.md) | `ab146ea` |

## 5. Operations, agent and privacy

| # | Decision | Date | Who decided | Data | Likely version | Record | Commit |
|---|---|---|---|---|---|---|---|
| 19 | No retraining; fix the freight field first | 2026-12-18 | Sponsor | **Words only** | `data/next_quarter/`, `490d334` | [LEARNINGS, Day 9](../LEARNINGS.md) only | `20c42cd` |
| 20 | Alert when the flag rate moves 5 points | 2026-12-18 | Sponsor | Not needed | - | [Deployment plan](13-deployment-and-support-plan.md) | `80528ea` |
| 21 | Retraining tests A, B and C, and a quarterly review | 2026-12-18 | Sponsor | Not needed | - | [Monitoring plan](09-monitoring-and-retraining-plan.md) | `cb88afc` |
| 22 | Nightly input checks | 2026-12-18 | Sponsor | Not needed | - | [Monitoring plan](09-monitoring-and-retraining-plan.md) | `0bb8a5e` |
| 23 | Five go-live items that cannot be waived | 2026-12-18 | Sponsor | Not needed | - | [Go-live checklist](17-go-live-checklist.md) | `d20f9eb` |
| 24 | Audit review changes, **as a design** | 2026-12-18 | Sponsor | Not needed | - | [Monitoring plan](09-monitoring-and-retraining-plan.md) | `49aeef9` |
| 25 | One lead for each alert | 2026-12-18 | Sponsor | Not needed | - | [Monitoring plan](09-monitoring-and-retraining-plan.md) | `dbbc2ee` |
| 26 | Second approver above $10,000, then above $10,000 per vendor in 30 days | 2026-12-19 | **Missing.** The Controller still has to confirm the limits | Not needed | - | [Agent rules](18-agent-rules.md) | `34759ba`, `f992e97` |
| 27 | Agent rule changes and the code bypass control, **as a design** | 2026-12-19 | Sponsor | Not needed | - | [Agent rules](18-agent-rules.md) | `a69169d`, `43e8552` |
| 28 | Clerk rule: managers see team results only | 2026-12-19 | Sponsor | Not needed | - | [Privacy assessment](19-privacy-impact-assessment-track-3.md) | `5fced6d` |
| 29 | Hand over the project records now, and a service only after its own go decision | 2026-12-20 | Sponsor | Not needed | - | [Handover plan](22-handover-plan.md) | Same commit as this row |
| 30 | Fill the five ownership gaps before any live use | 2026-12-20 | Sponsor | Not needed | - | [Handover plan](22-handover-plan.md) | Same commit as this row |
| 31 | Until someone is named to stop it, the agent runs only in working hours, started by a person, never on a schedule | 2026-12-20 | Sponsor | Not needed | - | [Handover plan](22-handover-plan.md) | Same commit as this row |
| 32 | The sponsor and the Controller are two people | 2026-12-20 | Sponsor | Not needed | - | [Handover plan](22-handover-plan.md) | Same commit as this row |
| 33 | A risk scoring 15 or more blocks go-live | 2026-12-20 | Sponsor | Not needed | - | [Risk register](11-risk-register.md) | `ea7314e` |

## 6. How far this evidence can be trusted

- **The fingerprints still match.** On 2026-12-19, all 10 sealed data files, the frozen match rules and the frozen model matched their recorded fingerprints. The data files match once Windows line endings are converted back, so a direct check on a Windows copy will look like a failure.
- **The first sealed batch was sealed and opened 27 seconds apart.** Commits `a3861c4` and `e397c4d` show the right order. They cannot show that nobody looked at the data earlier.
- **Approvals are typed text, not signatures.** Every commit comes from one Git account, and Claude wrote the approval lines on the sponsor's instruction. A real project needs each approver to sign from their own login.
- **One person played sponsor and project lead.** That would fail a separation of duties check.
- **Three decisions (9, 11 and 19) are recorded only in the learning log,** which is not a controlled document.
- **One header is misleading.** The [data requirements](07-track-3-data-requirements.md) still say "Draft", although the sponsor approved the Day 8 settings inside.

## 7. Fixing the gaps [Proposed]

**For decisions already made:** the sponsor reviews the 10 with no decider and dates each answer **today, marked as a late confirmation**. Never backdate a sign-off.

**For every new decision,** the record must hold these four lines before it counts as approved:

| Line | Example |
|---|---|
| **Decision and date** | No-go for weekly use, 2026-12-18 |
| **Who decided** | Name and role, from their own login |
| **Data version** | `data/day8_sealed/`, commit `d149078`, fingerprints in `manifest.json` |
| **Evidence** | The script that was run, and its saved result |

## Decisions needed

1. **Sponsor:** confirm or reject the 10 decisions with no decider: 1 to 8, 15 and 26.
2. **Sponsor:** adopt the four-line rule for new decisions.
3. **Controller:** confirm the $10,000 and 30-day limits in decision 26.
4. **Internal Audit:** is Git history enough evidence, or is a separate approval system needed?
