# MLOps and ERP Change Management: Operating a Model After Go-Live

**Status:** Draft operating approach for discussion. No model is funded. This applies only if one is approved later.
**Data:** Synthetic practice lab. Costs are **[Estimate]**; schedules and limits are **[Judgment]** placeholders for the sponsor and the change board to set.
**Related:** [Phase V evaluation gate](08-phase-5-evaluation-gate.md), [Human-in-the-loop design](09-hitl-design-invoice-triage.md)

## Decision requested

1. The change board approves the **retraining guardrails once**. After that, a retrain that passes them goes live as a **pre-approved standard change**. (Updated 2026-12-18: a quarterly review decides whether a retrain is needed. See the [monitoring and retraining plan](09-monitoring-and-retraining-plan.md).)
2. Name a **model owner** who is accountable for how the model performs after go-live, not just at launch.
3. The **match rules stay ready as the permanent fallback**.

## What MLOps is

MLOps is the set of routines that keeps a model working after go-live: **versioning, retraining, monitoring and rollback.** It does for a model what change management and production support do for an ERP. Most of a model's cost and risk comes after go-live. In this lab that is a large part of the $15,000-a-year running cost **[Estimate]**.

## The four parts

| Part | What it means | AP example | ERP equivalent |
|---|---|---|---|
| Versioning | Record code, training data snapshot, model file and settings together. If any one changes, it is a new version | The 0.10 threshold is versioned with the model; the lab reproduces every file byte for byte | Transport or patch build number, but ERP does not version data |
| Retraining | Rebuild on recent data when a quarterly review or an investigated alert shows it is needed. Each retrain is a candidate, not an automatic upgrade | It must pass the Phase V acceptance criteria, including beating the rules on a sealed test | Patch tested before production, but this change recurs and can make things worse |
| Monitoring | Check system health, data drift and decision quality | Job finished before the payment run; new invoice formats; override rate and seeded-case catch rate | Job monitoring and incident tickets, but an ERP does not degrade on its own |
| Rollback | Keep the previous version ready and switch back with one setting | Previous model, or the match rules plus the discount-date sort | Backout plan, usually easier here, but the previous model may also be stale |

## Monitoring layers

| Layer | Question | Signal | Owner |
|---|---|---|---|
| System health | Did scoring run on time? | Job finished before the payment run | IT operations |
| Data drift | Do today's invoices look like the training data? | Share of invoices without a PO, new suppliers, new formats | Model owner |
| Decision quality | Are the decisions still right? | Override rate, seeded-case catch rate, duplicates found after payment | AP manager and model owner |

Decision quality is the hardest layer to measure, because the truth arrives weeks later. The reason codes and overrides from the human-in-the-loop design are the early warning.

## How it compares with ERP change management

| | ERP change management | MLOps |
|---|---|---|
| What changes | Code and configuration | Code, configuration, data and the model |
| Why it changes | Someone asks for a change | Someone asks, or the data shifts with no request at all |
| Testing | Pass/fail scripts | Statistical acceptance criteria on a sealed test; some errors are expected |
| Approval | Change board approves each change | Change board approves the guardrails once; retrains that pass go through as standard changes |
| Between releases | Stable | Slowly degrades unless monitored |
| Rollback | Often hard (conversions, interfaces) | Usually easy, but only the rules never go stale |

**What carries over:** environments (DEV, TEST, PROD), segregation of duties, audit trail, backout plans and the release calendar.
**What is new:** data versioning, drift monitoring and a model owner accountable after go-live.

## The standard change for retraining

**Covered:** the same model type, retrained on newer rows of the same data sources and features, passing the same acceptance criteria, with the threshold inside the approved range.

**Control:** someone other than the model owner confirms each retrain passed its criteria before it goes live.

**Back to the change board if:**

| Trigger | Why |
|---|---|
| Acceptance criteria change | The definition of "good enough" has changed |
| New data source or feature | Scope, privacy and leakage risk |
| A different kind of model | New failure modes; old test results no longer apply |
| Threshold outside the approved range | Changes who is held and what each mistake costs |
| A bigger role for the model (such as releasing holds) | Changes the human-in-the-loop design |
| A retrain fails its criteria, or an incident occurs | Someone must decide to keep, roll back or pause |

## Open questions for the sponsor

1. How often should the model be retrained, and what drift level triggers an early retrain? **Answered 2026-12-18:** reviewed quarterly; drift starts an investigation, not a retrain.
2. Who is the model owner, and who independently confirms each retrain passed?
3. What is the approved threshold range?
4. How long are old model versions and training data snapshots kept for audit?
