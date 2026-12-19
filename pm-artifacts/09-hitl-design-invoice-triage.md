# Human-in-the-Loop Design: Invoice Hold Triage

**Status:** Draft design for discussion. No triage model is funded. This design applies only if one is approved later.
**Data:** Synthetic practice lab. Every limit and percentage below is a **[Judgment]** placeholder for the controller to set.
**Related:** [Phase V evaluation gate](08-phase-5-evaluation-gate.md), [Phase II data feasibility](03-phase-2-data-feasibility.md), [AI assistant risks and controls](06-ai-assistant-risks-and-controls.md)

## Decision requested

Agree the principle before any build: **the model can sort, explain and recommend. It never releases a hold or stops a payment by itself.** A named person makes every decision that affects payment.

## Levels of human control

| Level | Who acts | Use in AP |
|---|---|---|
| Human-in-the-loop | The model suggests; a person approves each action | Releasing holds and acting on duplicate flags |
| Human-on-the-loop | The system acts; a person watches and can step in | Sorting the hold queue |
| Human-out-of-the-loop | The system acts alone | Not allowed for anything that affects payment |

The more money or risk an action carries, the closer the person sits to the decision.

## Who sees what, and who decides

| Role | Sees | Decides | Cannot do |
|---|---|---|---|
| Model | Invoice, PO, receipt, match result, supplier history | Nothing. It ranks the queue and suggests an action | Release, hold or pay anything |
| AP clerk | The hold, the 3-way match, a risk band (High, Medium or Low), the top 2 or 3 reasons, the suggested action and the discount date | Release, chase (buyer, receiving or supplier) or escalate. A reason code is required when they disagree with the model | Change thresholds |
| AP lead | Releases the clerk proposes above the value limit, and every duplicate flag | Second approval: any release over $10,000 **[Judgment]** and every duplicate flag | Approve their own releases |
| AP manager (process owner) | Daily dashboard: queue aging, override rate, and a 5% sample of Low-band releases **[Judgment]** | Duplicate flags over $25,000 **[Judgment]** before the payment run; approves threshold changes | Edit the model |
| Model owner (analytics) | Monthly override rates, drift, and misses found later | Proposes retraining or threshold changes | Act on individual invoices or payments |
| Controller (sponsor) | Monthly results: hours saved, overpayments caught, overrides | Policy: what the model may do, the value limits and the stop rules | — |
| Internal audit | The full decision log: model suggestion, person, decision, reason code and time | Whether the controls work | — |

## Controls

1. **Segregation of duties.** The people who build the model do not approve payments, and the people who approve payments do not change the model.
2. **Reasons, not bare scores.** Each suggestion shows a risk band and the reasons behind it (for example, "price 4% above PO; 3 similar bills from this supplier this quarter") so the clerk can check it.
3. **Seeded test cases.** A few known-bad test invoices go into the queue each week. Track how many are caught, for the team and by risk band. Each clerk sees their own result ([clerk rule](19-privacy-impact-assessment-track-3.md), approved 2026-12-19).
4. **Scoring before the payment run.** Every invoice selected for the run is scored, with time left for people to review the flags before money is released.
5. **Fallback.** If the model is down, the queue sorts by discount date and work continues. Before go-live, the controller decides in writing whether the payment run proceeds when scoring has failed.
6. **Decision log.** Every suggestion and decision is kept for audit.

## Stop rules **[Judgment]**

| Signal | Possible meaning | Action |
|---|---|---|
| Clerks override more than 30% of suggestions | The model is wrong or not trusted | Model owner reviews; the controller decides whether to pause |
| Clerks override fewer than 2%, or agree 99% | Rubber-stamping, easy cases, or a model that just repeats the rules | Check seeded-case catch rate, review time per hold, agreement by risk band and a blind sample |
| A seeded bad invoice is released | The review is not working | Coach the clerk. The AP lead reviews recent releases **of that type by everyone** first, and one clerk's only if the evidence points there |
| A duplicate is paid after being flagged | The control failed | Report to the controller and audit; pause automatic sorting until fixed |

**Blind sample:** each month some clerks decide a few holds without seeing the model's suggestion. If their decisions match the model, they are thinking independently. If they differ, the suggestion had been steering them.

## What this design gives back

Phase II closed the triage model because **Oracle never records whether a hold was chased, so the training label did not exist.** The reason code on every clerk decision records that label. After a few months of decisions, the triage case could be reopened with real labels instead of guesses.

## Open questions for the sponsor

1. What value limits trigger a second approval and an AP manager review?
2. If scoring fails before a payment run, does the run proceed or wait?
3. Who owns the seeded test cases, and who checks the results?
4. How long is the decision log kept, and who can read it?
