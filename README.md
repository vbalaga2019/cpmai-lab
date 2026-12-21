# CPMAI lab: should AI triage accounts payable invoice holds?

> **A self-directed lab on synthetic data.** Every figure is made up or estimated. It practices the PMI-CPMAI method on a problem I know from ERP programs, not a client project. The sponsor, CFO and other approvers are roles I played.

<!-- VIDEO: replace VIDEO_URL and remove these comment marks once the link is ready
**[Watch the walkthrough](VIDEO_URL)**
-->

## The answer

**No. The free match rules already do the job, so the $50,000 AI build stays unspent.** I took three ideas through CPMAI gates, built three working prototypes, and approved none for live use.

The one request to the sponsor: up to 120 hours ($5,400, plus IT time) to test the match rules on one month of real invoices. That could change the answer.

[Read the 10-slide sponsor deck (PDF)](pm-artifacts/25-sponsor-deck.pdf)

## The problem

In an Oracle-style procure-to-pay process, invoices that fail the 3-way match (PO, receipt, invoice) go on hold, and AP clerks work each one by hand. About 18% of invoices land on hold, which costs **about $79,000 a year in review time** (range $41,000 to $211,000, depending mostly on minutes per hold).

**The bar for AI:** three match rules already caught 899 of 900 exceptions in 5,000 invoices. Any AI must beat that by enough to cover its cost.

## Final results

| Track | What the tests showed | Decision |
|---|---|---|
| **1. Invoice hold model** | On a sealed test of 5,000 invoices, the model and the match rules made identical calls | **No-go.** Keep the rules |
| **2. AI assistant for clerks** | Loses about $5,200 a year and never pays back (estimate) | **No-go** on paper, before any build |
| **3. Supplier overcharges** (practice) | A counting report with no AI found 19 of 20 overchargers in a sealed test. But 11 of the 30 suppliers it listed were honest, and 32% of the overpaid money was gone before listing (target: 24% or less) | **No-go for weekly use.** One run on past invoices is allowed once conditions are met. The AI version was stopped |

Go-live readiness: **0 of 25 checklist items closed**, and eight risks are at or above the limit.

### Is the model worth paying for?

![Net annual savings of the Day 5 model by threshold: a flat line at -$15,000, below today's match rules at $0](pm-artifacts/08-savings-by-threshold.png)

**No, at any threshold.** The model makes the same decisions as the match rules, so it saves nothing and costs an estimated $15,000 a year to run. The $50,000 build is not in the chart.

**A model can be 99.9% accurate and still not be worth buying.**

## What I built

### Clerk review screen

![Practice AP review queue: flagged invoices sorted by dollars at risk, with reasons, PO and receipt figures, and Approve, Send to buyer and Reject buttons](pm-artifacts/proof/v11-1-queue-top.jpg)

*Version 11 of the practice screen. All supplier names are fictional.*

Flagged invoices come with the most money at risk first, plain-English reasons, and the model's flag next to the match rules. **The lesson:** evidence on a screen does not make a review a control. In a 20-invoice test, one untrained reviewer got 8 right. Following every flag would have scored 11.

### Invoice follow-up agent

![The agent looks up an invoice, names a price variance as the likely cause, and drafts an email that is not sent because nobody approved it](pm-artifacts/18-agent-draft-email.png)

It looks up a held invoice, names the likely cause and drafts an email to the supplier. It uses fixed rules, not an AI model, and is not connected to email or an ERP. A draft is released only after an approval, and every step is logged:

![The agent's audit log for two invoices: one draft approved and sent, one rejected with a reason](pm-artifacts/18-agent-audit-log.png)

*"Sent" means saved to a practice folder. Claude entered these approvals on my instruction, and the log says so.*

**Not ready for real suppliers.** A risk review found three ways around the approval step. The fixes are designed but not built.

### Model monitor

![Monitor results for the next quarter: overall red, with shifted prices, unknown vendors, flag rates and clerk overrides over their limits](pm-artifacts/10-monitor-red-six-checks.png)

It compares each new batch with the data the model learned from. When I changed the business on purpose, it turned red. Clerk decisions here are simulated.

## Approach by CPMAI phase

| Phase | 1. Invoice hold model | 2. AI assistant | 3. Supplier overcharges |
|---|---|---|---|
| I, Business Understanding | Conditional go | **No-go: never pays back** | Go for a report, with no AI |
| II, Data Understanding | **Closed: no reliable label** | Not started | Conditional go |
| III, Data Preparation | Practice only | Not started | Practice data built |
| IV, Model Development | **Keep the match rules** | Not started | **AI model stopped** |
| V, Model Evaluation | **No-go** | Not started | **No-go for weekly use** |
| VI, Model Operationalization | Plans only | Not started | Plans only |

## The leakage lesson

A small model scored 99.7%. I then added, on purpose, a column AP only knows after investigating: the cause of the problem. The score rose to **100%**. On the day an invoice arrives that column is blank, and the same model **missed all 175 problem invoices**. A date-based split did not catch it.

**The better test score belonged to the worse model.** A perfect score is a reason to check, not to celebrate.

## Testing my own conclusions

- **Sealed tests.** Each final test had its rules committed first and was opened once.
- **Stress test.** My synthetic data let the 2% price rule win by design. With 25% overlap between real overcharges and agreed price rises, a decision tree made fewer mistakes overall but missed more overcharges. The winner then depends on what each mistake costs: a finance decision.
- **Predictions.** I wrote down a prediction before most results: 70 of 149 were fully right (47%). [LEARNINGS.md](LEARNINGS.md) shows every gap.
- **Reproducible.** On 2026-12-20, `run_all.py` deleted the generated files in a fresh clone and rebuilt them in 48 steps, using only `requirements.txt`. Git found no difference from the committed files. Sealed tests and saved answers are kept, not remade.

## What this lab cannot show

- **How often these problems happen on real invoices.** That is why the next step is a real-data test, not a better model.
- **Independent approval.** One person played every role, and Claude helped build and review the work.
- **Legal compliance.** The privacy and compliance documents are drafts that no lawyer has reviewed.

## Run it yourself

Needs Git, Python 3.12 and [uv](https://docs.astral.sh/uv/). Tested on Windows.

```
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/Scripts/python.exe run_all.py
```

It takes about 9 minutes. Use `--list` to see each step. It does not call Claude or open a sealed test again.

To see the clerk screen, run `.venv/Scripts/python.exe -m http.server 8000 --directory app` and open http://localhost:8000.

## Project management artifacts

Most are drafts. Each document states its own status.

**Final report and governance**

| Artifact | What it covers |
|---|---|
| [Sponsor deck (PDF)](pm-artifacts/25-sponsor-deck.pdf) and [outline](pm-artifacts/25-sponsor-deck-outline.md) | The final recommendation, in 10 slides |
| [Retrospective and iteration 2 plan](pm-artifacts/12-retro-and-iteration-2.md) | What went well, what didn't, and the next three improvements |
| [Decision and sign-off index](pm-artifacts/21-decision-and-sign-off-index.md) | 33 decisions, the data behind them, and missing sign-offs |
| [System and owner register](pm-artifacts/24-system-and-owner-register.md) | Every system and document, with status and owner |
| [Risk register](pm-artifacts/11-risk-register.md) | Scored risks and the go-live limit |
| [NIST AI RMF audit](pm-artifacts/11-nist-audit.md) | Self-assessment against the NIST framework |
| [Privacy impact assessment](pm-artifacts/19-privacy-impact-assessment-track-3.md) | Personal data, including data about clerks |
| [Compliance checklist](pm-artifacts/20-compliance-checklist-track-3.md) | GDPR, CCPA and EU AI Act, for counsel to review |

**Phase I: Business Understanding**

| Artifact | What it covers |
|---|---|
| [Phase I go/no-go: hold triage](pm-artifacts/phase-1-go-no-go.md) | The first gate decision |
| [Go/no-go summary](pm-artifacts/01-go-no-go.md) | The follow-up: no-go on building the hold model |
| [Baseline](pm-artifacts/02-baseline.md) | What exceptions cost today |
| [ROI and iteration plan](pm-artifacts/02-roi-and-iteration-plan.md) | Value, cost and staged funding |
| [Phase I go/no-go: AI assistant](pm-artifacts/06-phase-1-assistant-go-no-go.md) | Why the assistant never pays back |
| [AI assistant risks and controls](pm-artifacts/06-ai-assistant-risks-and-controls.md) | What would need controlling if it were built |
| [Track 3 scope statement](pm-artifacts/07-track-3-scope-statement.md) | In scope, out of scope and assumptions |
| [Track 3 solution sketch](pm-artifacts/07-track-3-solution-sketch.md) | Data flow and integration points |
| [Track 3 team and skills plan](pm-artifacts/07-track-3-team-and-skills-plan.md) | Roles and effort |

**Phases II and III: Data Understanding and Preparation**

| Artifact | What it covers |
|---|---|
| [Data inventory and labeling plan](pm-artifacts/03-data-inventory-and-labeling-plan.md) | Oracle sources, owners and label rules |
| [Phase II gate: data feasibility](pm-artifacts/03-phase-2-data-feasibility.md) | Why the hold model closed: no reliable label |
| [Phase III gate: features and readiness](pm-artifacts/04-feature-list-and-readiness-gate.md) | Features, leakage checks and modeling readiness |
| [Track 3 data requirements](pm-artifacts/07-track-3-data-requirements.md) | What data the overcharge work needs |
| [Track 3 Phase I and II gates](pm-artifacts/07-track-3-phase-1-2-gates.md) | Decisions and conditions |

**Phases IV and V: Model Development and Evaluation**

| Artifact | What it covers |
|---|---|
| [Build, buy or prompt decision](pm-artifacts/05-build-buy-prompt-decision.md) and [memo](pm-artifacts/05-build-buy-prompt-memo.md) | Rules, two models and Claude, compared |
| [Phase V evaluation gate](pm-artifacts/08-phase-5-evaluation-gate.md) | Acceptance criteria and the no-go |
| [Model card: classifier v0.1](pm-artifacts/23-model-card-classifier-v0.1.md) | What the model does, and why it is not approved |
| [Model card: Window 20 supplier report](pm-artifacts/14-model-card-window-20-report.md) | Results, limits and conditions for use |

**Phase VI: Model Operationalization** (plans only; nothing is live)

| Artifact | What it covers |
|---|---|
| [Human-in-the-loop design](pm-artifacts/09-hitl-design-invoice-triage.md) | Who decides, and when |
| [Clerk screen design](pm-artifacts/11-clerk-screen-design.md) and [practice app review](pm-artifacts/12-clerk-review-app.md) | What a clerk needs to trust a flag |
| [Monitoring and retraining plan](pm-artifacts/09-monitoring-and-retraining-plan.md) | Checks, alert limits and retraining tests |
| [MLOps and change management](pm-artifacts/10-mlops-and-change-management.md) | Running a model alongside an ERP |
| [Deployment and support plan](pm-artifacts/13-deployment-and-support-plan.md) | Environments, support and rollback |
| [Pilot design](pm-artifacts/15-pilot-design-window-20-report.md) | One run of the supplier report on past invoices |
| [Incident runbook](pm-artifacts/16-incident-runbook.md) | What to do when something goes wrong |
| [Go-live checklist](pm-artifacts/17-go-live-checklist.md) | 25 items in four stages |
| [Agent rules](pm-artifacts/18-agent-rules.md) | What the agent may do, and its weak points |
| [Handover plan](pm-artifacts/22-handover-plan.md) | Who takes over what, with a RACI |
| [AP clerk adoption plan](pm-artifacts/26-ap-clerk-adoption-plan.md) | Training, and when to disagree with a flag |

**Also here:** [LinkedIn post text on the leakage lesson](pm-artifacts/linkedin-post-1.md)

## Repo map

- `run_all.py`: rebuilds the lab from raw data to monitoring
- `notebooks/`: the numbered scripts; `ap_match.py` holds the match rules
- `app/`: practice clerk review screen
- `agent/`: practice invoice follow-up agent
- `pm-artifacts/`: every document listed above
- `data/`: synthetic data; `data/sealed/` and `data/day8_sealed/` hold the sealed tests
- [LEARNINGS.md](LEARNINGS.md): every step, with my prediction, the answer and the gap
- [STUDY-PLAN.md](STUDY-PLAN.md): the 12-day plan and exam coverage
