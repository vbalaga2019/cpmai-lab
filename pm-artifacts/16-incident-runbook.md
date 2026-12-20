# Incident Runbook: Invoice Exception Model and Invoice Agent

**For:** whoever is on call, the AP lead, the AP process owner and the model owner
**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-18
**Status:** Draft. One tabletop walk-through by one person on 2026-12-19 (role play, not timed) led to Card E and changes to Cards A and D. Card F, for the invoice agent, was added 2026-12-20. Not yet rehearsed with the real people. **No model is live.** Deadlines are **[Judgment]** until the sponsor confirms them
**Related:** [Monitoring and retraining plan](09-monitoring-and-retraining-plan.md) | [Deployment and support plan](13-deployment-and-support-plan.md)

## Start here

**1. Could a wrong payment go out in the next run?**

| Answer | Priority | Act within |
|---|---|---|
| **Yes, or not sure** | **P1** | 30 minutes. Call the AP process owner now |
| No, but the queue or a check is broken | P2 | 2 hours on a payment-run day, otherwise next working day |

**2. Find your situation**

| What you see | Go to |
|---|---|
| Scoring late or failed, or a data check failed | Card A |
| Flag rate, inputs or unknown vendors red | Card B |
| Clerks releasing many flags (overrides red) | Card B |
| A bad invoice was released, or a duplicate was paid | Card C |
| Switched to the match rules, and they are holding far more or fewer than normal | Card E |
| The invoice agent drafted, approved or sent something wrong, or someone used it who should not have | Card F |

**3. Three rules**

- **The match rules are the fallback.** Asking for the switch is safe, and nobody is blamed for it. Check that the rules are healthy first (Card D).
- **Do not retrain, or change the threshold, during an incident.**
- **Write down the time of every step.** Audit will ask.

## Card A: scoring or data failure

| Step | Who | Action |
|---|---|---|
| 1 | IT on-call | Check which step failed: extract (due 01:00), data checks (01:30) or scoring (03:00) |
| 2 | IT on-call | Rerun the failed step **once** |
| 3 | IT on-call | **Data good:** if it fails again, or is not ready 2 hours before the payment-run cut-off, use Card D. **Data bad:** do not use Card D; go to step 6 |
| 4 | AP lead | Tell clerks by 08:00 which queue they are working from |
| 5 | Data owner | If a data check failed, find out what changed in the extract |
| 6 | AP process owner | **Data bad:** warn the Controller at least 3 hours before the cut-off **[Judgment]** that the run may need a delay. The Controller decides |

**Never score data that failed its checks, and never run the match rules on it.** Both would be judging wrong numbers.

## Card B: the monitor is red

| Step | Who | Action |
|---|---|---|
| 1 | Model owner | Note which checks are red **and which are still green**. Green checks rule causes out |
| 2 | Model owner, AP lead | Open 20 of the invoices behind the alert, beside the PO and the actual bill |
| 3 | Data owner | Ask: did the extract, an Oracle update or a supplier's billing change? |
| 4 | AP process owner | Ask: did an AP policy change? |
| 5 | Model owner | Check whether the match rules have the same fault |
| 6 | AP process owner | If the cause is not clear before the payment run, decide on Card D |
| 7 | AP lead | If the flag rate **fell**, sample that week's unflagged invoices, unpaid ones first |

## Card C: a bad invoice got through

| Step | Who | Action |
|---|---|---|
| 1 | AP lead | **Not yet paid:** put it on hold now. **Paid:** tell the AP process owner and start recovery with the supplier |
| 2 | AP lead | Log it as a "model miss" or "clerk release", with the invoice number and amount |
| 3 | AP process owner | Was it flagged? **Yes:** review recent releases **of that type by everyone** first, and one clerk's only if the evidence points there ([clerk rule](19-privacy-impact-assessment-track-3.md)). **No:** ask the model owner why it was missed |
| 4 | Model owner | Look for the same pattern in unpaid invoices |
| 5 | AP process owner | If a flagged duplicate was paid, pause the model the same day (Card D) and tell the Controller and internal audit |

## Card D: switch to the match rules

| Step | Who | Action |
|---|---|---|
| 1 | AP process owner, or back-up | Give the instruction and the reason |
| 2 | IT support | Raise an emergency change and switch the queue to "rules only". Target: 30 minutes |
| 3 | IT support | Confirm the rules checked every invoice, and compare the share held with a normal night. **More than 5 points away: the switch is not confirmed. Tell the AP process owner and use Card E** |
| 4 | AP lead | Tell clerks: same screen, no model suggestions |
| 5 | AP process owner | Tell the sponsor |

**Check first:** does the fault also hurt the rules? If it does, switching will not fix it. Fix the source, and use Card E until it is fixed.

**Turning the model back on** needs a sponsor decision, on evidence, not only a fixed ticket.

## Card E: the match rules are wrong too

Use this when the model is down or not trusted, and the rules are holding far more or fewer invoices than normal.

| Step | Who | Action |
|---|---|---|
| 1 | AP process owner | **Keep every hold. Release nothing unreviewed,** even if the cause looks obvious |
| 2 | AP lead, or IT on-call at night | Open 20 of the held invoices beside the PO and the actual bill. Count the real problems |
| 3 | AP process owner | Tell the Controller 3 hours before the cut-off **[Judgment]**: how many are held, how many are due today, and how many can be reviewed in time |
| 4 | Controller | Decide: run without the held invoices, delay the run, or add an extra run later |
| 5 | AP lead | Review invoices due today first, then those where paying late costs most, such as a supplier who may stop shipping |
| 6 | Data owner | Fix the source |
| 7 | AP process owner | Tell the sponsor which suppliers will be paid late, and why |

**If the rules are holding far fewer than normal,** bad invoices may be getting through. Sample the invoices not held before the run, unpaid ones first.

**Time check:** clerks x minutes left / minutes per invoice. Two clerks with 2 hours, at 10 minutes each, review 24.

## Card F: stop the invoice agent

Use this for a wrong or suspicious draft, an approval nobody recognises, a changed log, or a vendor asking about an email we did not mean to send. **Anyone in AP or IT may stop it [Proposed]. If in doubt, stop it.**

| Step | Who | Action |
|---|---|---|
| 1 | Whoever sees it | **Do not type `APPROVE`.** Press Ctrl+C or close the window. Nothing is sent without an approval |
| 2 | Whoever sees it | Call the AP process owner by day, or IT on-call at night **[Proposed]**. Treat it as **P1** if an email has gone out or a payment could be affected |
| 3 | IT support | Remove everyone's access to run the agent. **There is no stop switch in the agent yet,** so access is the only control |
| 4 | IT support | Copy `agent/audit_log.csv` and the `agent/` email folders somewhere safe. **Do not edit, delete or tidy anything** |
| 5 | AP lead | Hold every approved email not yet sent: `waiting_for_second` and `waiting_for_address` |
| 6 | AP lead | List every approval since the last known good one: invoice, vendor, dollars, approver. Check each against the PO and the actual bill |
| 7 | Procurement Manager | For each wrong email that went out, contact the vendor using details already on file. Withdraw the request in writing |
| 8 | AP process owner | Tell the sponsor, and the Controller if money is affected. Tell internal audit if the log or an approval looks altered |
| 9 | Data Protection Officer | Decide whether personal data was exposed, and whether anyone must be told. Legal deadlines can be short, so ask the same day |

**If a vendor replies with new bank details,** do not act on it. Use the normal supplier change procedure, and call a number already on file.

**Meanwhile,** clerks write to vendors themselves, as they do today. No payment depends on the agent.

**Turning it back on** needs a sponsor decision, with the cause found, the fix tested, and the log checked against the copy.

**Until someone is named to stop it,** the agent runs only in working hours, started by a person, and never on a schedule (approved by the sponsor 2026-12-20, practice role).

## Message to send

> **Invoice queue: [what happened], found at [time].**
> Effect: [number] invoices, [payment run affected, or not].
> We are working from: [model / match rules].
> What you need to do: [action, or nothing].
> Next update: [time]. Owner: [name].

## Closing an incident

The AP process owner closes it when all five are written down:

1. Cause
2. Invoices and dollars affected
3. Fix, and proof that it worked
4. Who owns any follow-up, and by when
5. Date to look again

The model owner writes the short note within 5 working days.

## Practice case: the freight problem (Day 9, practice data)

| Step | What happened |
|---|---|
| **Alert** | Flag rate 18.1% to 36.0%. Both price-gap inputs, unknown vendors and overrides (simulated clerk) also red |
| **Priority** | P2: too many holds, not a wrong payment |
| **Still green** | Quantities, dates, amounts and duplicate warnings. Something about **price** had changed |
| **20 invoices** | Example I01736: goods price matches the PO exactly at $8.35, with $82.73 of freight on its own line |
| **Cause** | The extract sent only the invoice total, so freight looked like a price increase |
| **Switch to the rules?** | **No.** The rules had the same fault, and were worse: 273 false alarms against 221 |
| **Fix** | Send freight as its own field. False alarms fell to 0 for both |
| **Closed with two checks still red** | More real exceptions, and 20 new vendors: both true, neither a fault |

**The lesson:** the usual fallback would have made this incident worse. Check the rules before switching to them.

## Rehearse it

Before any pilot, run this practice case with the real people and time it. Then run Card D once in TEST and once in production.

| Pass mark **[Judgment]** | |
|---|---|
| Right card chosen | 5 minutes |
| AP process owner reached, or back-up | 15 minutes |
| Switched to the rules and confirmed | 30 minutes |

## Open questions

1. **Controller:** if scoring fails, does the payment run go ahead on the match rules? Cards A and E assume yes, without the held invoices. It must be confirmed in writing, with who decides on a delay or an extra run.
2. **AP process owner:** who can be reached at night before a payment run?
3. **Sponsor:** confirm who may stop the agent, by day and at night (Card F).
4. **IT support:** should the agent have a stop switch that blocks every user at once? It is not built.
5. **Model owner:** should the input checks run every night instead of weekly? **Answered 2026-12-18 by the sponsor (practice role):** yes, every night, over the last 5 working days.
