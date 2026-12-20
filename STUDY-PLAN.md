# CPMAI Study Plan

Aligned to the **PMI-CPMAI Exam Content Outline (September 2025)**, with the **CPMAI Methodology Overview Guide (2025)** as the reference for each phase. Page numbers below refer to that guide.

Each day follows the same loop: plan in business terms, predict, run, score the prediction, then a sponsor takeaway and a row in `LEARNINGS.md`. Synthetic data only. Commit and push only when asked.

## The exam at a glance

| Item | Detail |
|---|---|
| Questions | 120: 100 scored, 20 unscored pretest questions mixed in |
| Time | 160 minutes, no scheduled breaks (about 1 minute 20 seconds a question) |
| Before booking | The PMI-CPMAI Exam Prep Course must be completed |
| Attempts | Up to three within one year of eligibility |

| Exam domain | Share of questions | Main CPMAI phases |
|---|---|---|
| I. Support Responsible and Trustworthy AI Efforts | 15% | All six |
| II. Identify Business Needs and Solutions | 26% | I |
| III. Identify Data Needs | 26% | II, with parts of III |
| IV. Manage AI Model Development and Evaluation | 16% | III, IV, V |
| V. Operationalize AI Solution | 17% | VI |

**Domains II and III are over half the exam,** and they are where Days 1 to 5 are strongest. Domains IV (evaluation) and V are where the lab has done least.

## Coverage of the exam tasks so far

Status: **Done** = practiced with a deliverable; **Partial** = touched, but a key part is missing; **Gap** = not yet practiced.

### Domain I: Support Responsible and Trustworthy AI Efforts (15%)

| Task | Where practiced | Status | Planned |
|---|---|---|---|
| 1 Oversee privacy and security plan | Day 4 PII review; Day 5 extension: data sent to an AI provider | Partial: no privacy impact assessment, access controls or encryption plan | Day 11 |
| 2 Manage AI/ML transparency | Days 4 and 5: model drivers, checklist vs scorecard, vendor demo questions | Partial: no model documentation (model card) or audit trail of model decisions | Days 9, 11 |
| 3 Conduct bias checks | Day 4 supplier size bias and small-numbers effect | Partial: no fairness metric on model outputs, no bias monitoring | Days 9, 10 |
| 4 Monitor regulatory and policy compliance | Mentioned only (GDPR, Data Protection Officer) | Gap | Day 11 |
| 5 Manage accountability documentation and audit trail | Go/no-go memos with sign-off tables; git history | Partial: no versioning of data and models together, no chain of custody for test data | Days 8, 11 |

### Domain II: Identify Business Needs and Solutions (26%)

| Task | Where practiced | Status | Planned |
|---|---|---|---|
| 1 Identify problem to be solved | Day 1 hold triage; Day 5 extension: working exceptions | Done | |
| 2 Evaluate initial AI feasibility | Days 1, 2 and 6: AI against rules and free alternatives | Done | |
| 3 Conduct risk assessments | Day 5 extension: risk register | Done | |
| 4 Develop AI project scope statement | Scope narrowed in memos | Partial: no formal statement of in and out of scope, assumptions and constraints | Day 7 |
| 5 Determine ROI | Days 2, 3 and 6 business cases | Done | |
| 6 Manage adoption and integration risks | Day 4 AP manager challenge; Day 5 extension: "capacity, not cash" | Partial: no change, training or adoption plan | Day 11 |
| 7 Draft AI solution | Not done | Gap: no architecture, data flow or integration points | Day 7 |
| 8 Define success criteria | Day 4 success and kill criteria | Done | |
| 9 Support business case creation | Go/no-go memos; procurement challenge | Done | |
| 10 Identify project resources | Not done | Gap: no team roles, skills or infrastructure plan | Day 7 |

### Domain III: Identify Data Needs (26%)

| Task | Where practiced | Status | Planned |
|---|---|---|---|
| 1 Define required data | Day 3 data inventory | Partial: no volume, sampling or granularity requirement written | Day 7 |
| 2 Identify data SMEs | Day 3 data owner review | Done | |
| 3 Identify data sources and locations | Day 3 inventory with Oracle tables and owners | Done | |
| 4 Coordinate AI workspace and infrastructure | Local Python environment and git only | Gap: no secure environment or storage plan | Day 7 |
| 5 Gather required data | Synthetic data generators | Partial: no real extraction or refresh process | Day 7 |
| 6 Check data privacy, compliance and access | Day 4 PII; Day 3 privacy approval for email checks | Partial: no data lineage or usage rights | Day 11 |
| 7 Oversee data evaluation | Day 3 quality scorecard, dirty data tests | Done | |
| 8 Determine if data meets solution needs | Day 3 feasibility gate | Done | |
| 9 Convey data understanding to leadership | Memos and charts | Done | |

### Domain IV: Manage AI Model Development and Evaluation (16%)

| Task | Where practiced | Status | Planned |
|---|---|---|---|
| 1 Oversee AI/ML model techniques | Day 5 tree vs logistic regression; build, buy or prompt | Done | |
| 2 Oversee model QA/QC | Saved model v0.1; leakage demo | Partial: no model versioning, testing protocol or peer review | Day 8 |
| 3 Manage model training | Date split, validation set | Partial: no hyperparameter tuning, cross-validation or experiment tracking | Day 8 |
| 4 Manage data transformation | Day 4 repeatable pipeline | Done | |
| 5 Verify data quality for go/no-go | Day 4 readiness gate | Done | |
| 6 Verify model ready for operationalization | Not reached | Gap | Day 9 |

### Domain V: Operationalize AI Solution (17%)

| Task | Where practiced | Status | Planned |
|---|---|---|---|
| 1 Create deployment plan | Day 10: deployment and support plan, go-live checklist | Done | |
| 2 Manage deployment | Day 10: go-live checklist only | Partial: nothing deployed, and 0 of 25 go-live items closed | |
| 3 Oversee model governance | Days 9 and 10: monitoring and retraining plan, change management, agent rules | Done | |
| 4 Oversee AI solution metrics | Day 10: drift test and monitor with alert limits, on practice data | Done | |
| 5 Prepare final report and lessons learned | `LEARNINGS.md` | Partial: no final report for stakeholders | Day 11 |
| 6 Manage transition plan | Not reached | Gap | Day 11 |
| 7 Oversee contingency plan | Day 10: incident runbook, rehearsed once by one person, not timed | Done | |

### Guide topics not yet practiced

- **Seven patterns of AI** (pages 8 to 12): only predictive analytics and conversational have been used. Day 12 drills all seven.
- **The four V's of data** (pages 15 to 16): volume, variety, velocity, veracity. Day 7.
- **Off-the-shelf, pretrained models and transfer learning** (pages 21 to 22). Day 8.
- **Trustworthy AI principles in every phase** (pages 28 to 29). Day 11.
- **Roles: data engineer, data scientist, MLOps engineer, sponsor** (pages 29 to 31). Day 7.

## Done

| Day | CPMAI focus | Ended with |
|---|---|---|
| 1 | Phase I: AI or rules? Pick one pattern for invoice holds | Conditional go: fund the data work first |
| 2 | Phase I: synthetic data, cost baseline, the "no AI" bar | Rules catch 899 of 900; sponsor challenge |
| 3 | Phase II: data quality, labels, feasibility | Close the hold model case; reopen on the payment terms report |
| 4 | Phase III and start of IV: features, leakage, pipeline, readiness gate | Real project back to Phase II; practice modeling allowed |
| 5 | Phase IV: classifier, LLM prompts, build/buy/prompt | Rules only |
| 5 extension (Fri Dec 11) | New Phase I: AI assistant for working exceptions | No-go; fund the free tools and fixes |
| 6 | Week 1 gate and Proof #1 | Gate passed with corrections; README draft and LinkedIn post written |
| 7 | Track 3, Phases I and II | Supplier report: go / conditional go; model: practice only, no funding |
| 8 | Track 3, Phases III and IV | Practice model stopped; only the Window 20 supplier report went to the sealed test |
| 9 | Track 3, Phase V | No-go for weekly live use; one run on past invoices allowed once conditions are met |
| 10 | Track 3, Phase VI | Go-live checklist (0 of 25 closed), monitoring plan and draft runbook; nothing approved for live use |
| 11 | Responsible AI, governance and handover, all tracks | NIST audit, risk register (eight risks block go-live), draft handover plan and sponsor deck; AP clerk adoption and training plan not written, carried forward |

## Next

Days 7 to 10 are **practice only (track 3)**. The data will be designed with problems the match rules miss, so a model can earn its place and Phases V and VI can be practiced. Every document carries that label, and nothing here overturns the no-go decisions on tracks 1 and 2.

### Day 6 (Sat Dec 12): Week 1 gate and Proof #1

- **CPMAI phases:** review of II to IV.
- **Exam domains:** review of Identify Data Needs (26%) and Manage AI Model Development and Evaluation (16%). Put the weight on the second: the data needs tasks are mostly done, model development and evaluation is only half covered.
- **Learn, 8:30 to 9:30: teach it back.** One topic per domain, in plain language, without notes: data leakage, label agreement and kappa, splitting by date, and why each gate ended where it did.
- **Review:** the tasks marked Partial in the coverage table: III-1 define required data, III-4 workspace, III-5 gather data, III-6 privacy and lineage, IV-2 model QA/QC, IV-3 training. IV-6 is not reviewed, because it is first practiced on Day 9.
- **Week 1 gate:** pass if every task marked Done in the coverage table can be explained without notes.
- **Build:** a README draft that maps the repo (three tracks, where each memo and notebook lives, "synthetic data only"), which also supports exam task I-5, the accountability trail.
- **Proof #1:** the first LinkedIn post, from the Day 4 story in `LEARNINGS.md` ("the better score was the worse model"), keeping the accuracy notes listed there. Optional Proof #2: two no-go decisions that avoided about $90,000 of builds (estimates).
- **Ends with:** a passed Week 1 gate, a README draft and the first LinkedIn post.

### Day 7: Track 3, Phases I and II, with the missing Phase I documents

- **Exam tasks:** II-4 scope statement, II-7 draft AI solution, II-10 project resources, III-1 define required data, III-4 workspace, III-5 gather data. Guide pages 13 to 17.
- **Build:** a one-page scope statement (in and out of scope, assumptions, constraints); a solution sketch (data flow from Oracle, where the model runs, integration points, who acts on its output); a team and skills plan (data engineer, data scientist, MLOps, AP lead, sponsor); a data requirements spec using the four V's; and the harder synthetic batch with disguised duplicates, wrong POs, freight and unit errors, and small steady overcharges.
- **Predict first:** how many of the new problem types the match rules miss.
- **Ends with:** Phase I and Phase II gates for track 3.

### Day 8: Track 3, Phases III and IV, with proper model training

- **Exam tasks:** IV-2 QA/QC and configuration management, IV-3 training, IV-4 data transformation, IV-5 data quality go/no-go, I-5 version control. Guide pages 17 to 23.
- **Build:** the pipeline for the harder data; a 70/15/15 split by date; cross-validation and a small hyperparameter search; an experiment log (each run's settings, data version and score); version numbers that tie each model to its data; a short comparison with an off-the-shelf option.
- **Predict first:** whether tuning moves the score much, and whether a model catches more of the new problems without flooding AP with false alarms.
- **Ends with:** a readiness gate and one candidate model.

### Day 9: Track 3, Phase V, Model Evaluation

- **Exam tasks:** IV-6 model ready for operationalization, I-2 transparency, I-3 bias checks, II-8 success criteria. Guide pages 23 to 26.
- **Build:** a single score on untouched data with precision, recall, F1 and a confusion matrix; business KPIs against the success and kill criteria agreed up front; a fairness check by supplier size; edge cases and deliberately tricky invoices; explanations of individual decisions; a model card; a pilot design with predictions locked and checked 30 days later.
- **Predict first:** whether the model meets the business targets, and which criterion is hardest to pass.
- **Ends with:** the go/no-go for live use, the CPMAI equivalent of user acceptance testing.

### Day 10: Track 3, Phase VI, Operationalization

- **Exam tasks:** V-1 deployment plan, V-2 deployment, V-3 model governance, V-4 solution metrics, V-7 contingency plan. Guide pages 26 to 28.
- **Build:** a deployment plan (batch or real time; on-premises or cloud; shadow mode first) and checklist; a monitoring dashboard with alert thresholds; a test for data drift and model drift on a later batch that has changed; retraining triggers and change control; rollback to the rules and an incident runbook.
- **Predict first:** how soon drift shows up, and what moves first: the inputs or the results.
- **Ends with:** a go-live checklist, monitoring plan and runbook.

### Day 11: Responsible AI, governance and handover across all tracks

- **Exam tasks:** I-1 privacy and security plan, I-4 regulatory compliance, I-5 accountability, II-6 adoption risks, III-6 data privacy and lineage, V-5 final report, V-6 transition plan. Guide pages 16 to 17 and 28 to 31.
- **Build:** a privacy impact assessment for track 3; a compliance checklist (GDPR, CCPA and the EU AI Act risk tiers) with owners; an audit trail index linking every decision, data version and sign-off; an adoption and training plan for AP clerks; a handover plan to operational support (the ERP hypercare equivalent) with a RACI; a final report for the sponsor covering all three tracks.
- **Predict first:** which trustworthy AI principle (ethical, responsible, transparent, governed, explainable) the lab has covered least.
- **Ends with:** a governance pack and the final report.

### Day 12: Exam practice and capstone

- **Build:** a drill mapping twelve ERP and AP use cases to the seven patterns; scenario questions weighted like the exam (about 26% each for business and data needs, 17% operationalize, 16% model development and evaluation, 15% responsible AI); a timed set of 30 questions in 40 minutes to practice exam pace; a review of every wrong answer against this coverage table. The LinkedIn post now comes on Day 6.
- **Ends with:** a list of weak tasks to revisit before booking the exam, and the final `LEARNINGS.md` summary.

## Effect on project status

| Track | Before Day 7 | After Day 12 |
|---|---|---|
| 1. Hold triage model (real) | Closed at Phase II | Unchanged |
| 2. AI assistant (real) | Phase I no-go | Unchanged |
| 3. Harder-data model (practice) | Not started | Through Phase VI, if the Day 9 evaluation is a go, plus a governance pack and final report |
