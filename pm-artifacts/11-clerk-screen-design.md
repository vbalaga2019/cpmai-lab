# Clerk Screen Design: What a Clerk Needs to Trust a Model Flag

**Status:** Draft design for discussion. No model is funded. This applies only if one is approved later.
**Data:** Synthetic practice lab. The supplier, invoice numbers, amounts and track-record figures in the sketch are made up. Value limits are **[Judgment]** placeholders for the controller to set.
**Related:** [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Phase V evaluation gate](08-phase-5-evaluation-gate.md)

## Decision requested

1. Agree the goal: **calibrated trust.** The screen helps clerks check a flag quickly, not persuade them to accept it.
2. Agree the review rules by risk (below): routine holds stay fast, high-value holds get an independent first look, and model-only flags require the clerk to open the evidence.
3. Budget for screen design and clerk testing as part of any build, not as an extra.

## Why the screen matters

| Failure | Result |
|---|---|
| Too little trust | Clerks ignore flags; the model saves nothing |
| Too much trust | Clerks accept without checking; the review stops working as a control |

Accuracy is proven in testing. Adoption is decided on this screen.

## What the screen shows

| Element | Example | Why it builds the right trust |
|---|---|---|
| Plain reason tied to the documents | "Billed 120 units; receipt shows 100 (PO 4471, line 2)" | The clerk can confirm it in under a minute |
| Documents side by side | PO line, receipt and invoice, with the mismatch highlighted | The clerk checks the evidence, not the score |
| Track record, not a probability | "Of the last 100 High flags, 91 were real problems" | Shows how often the model is right, and how often it is wrong |
| Rules compared with the model | "Match rules: passed. Model: flagged." | Shows where the model adds something new |
| Supplier context | "3 similar bills this quarter; 2 were real overcharges" | How similar cases ended |
| What the model does not know | "New supplier"; "receipt not posted"; "v1.3, scored 02:00" | Admitting a limit earns more trust than false confidence |
| What is at stake | Amount, payment run date, discount date | Tells the clerk how urgent and how costly |
| Easy disagreement | One click with a reason code, no penalty | Overrides are expected and are used to improve the model |

## What the screen leaves off

| Avoid | Why |
|---|---|
| Raw scores such as 0.87 | Looks precise, means nothing to a clerk |
| Technical feature names | A data science label, not an AP fact |
| More than 2 or 3 reasons | The real one gets buried |
| Flags on every invoice | Alert fatigue: clerks stop reading them |

## Review rules by risk

| Case | Can the clerk judge from the documents alone? | Design |
|---|---|---|
| Routine hold under $10,000 **[Judgment]** | Yes | Show the suggestion up front |
| High-value hold, $10,000 or more **[Judgment]** | Yes | The clerk records a first judgment, then the suggestion appears |
| Flagged only by the model (the rules passed), such as a duplicate of a paid invoice | No: nothing on this invoice's documents looks wrong | Show the reason; **Agree** is enabled only after the clerk opens the evidence |

Recording the clerk's first judgment before showing the suggestion measures independent agreement on every high-value hold, as a continuous check against rubber-stamping.

## Sketch

```
HOLD #88213   Supplier: Acme Parts (V099)   $40,250   Pays: Fri Dec 19 run
--------------------------------------------------------------------------
MODEL FLAG: HIGH (last 100 High flags: 91 real problems)
Match rules: PASSED   <- model sees something the rules did not

Why:
 1. Same amount and PO as invoice INV-7702, paid Dec 3
 2. Invoice number differs by one character (INV-7702 vs INV-77O2)

          PO 4471        Receipt R-310     This invoice    INV-7702 (paid)
Qty       100            100               100             100
Price     $402.50        -                 $402.50         $402.50
Date      Nov 20         Nov 28            Dec 12          Dec 1

Limits: scored 02:00 today, model v1.3
Suggested: hold as possible duplicate; confirm with supplier

[Open INV-7702 to enable Agree]   [Disagree: release ▾ reason]   [Escalate to AP lead]
```

## How to test it before go-live

1. Clerks work a practice queue with seeded problems, half with the screen and half without, to see whether catch rates and time per hold improve.
2. Ask clerks to explain in their own words why each flag was raised. If they cannot, the reasons need rewriting.
3. Check that overrides happen at a healthy rate (see the stop rules in the human-in-the-loop design).

## Open questions for the sponsor

1. What value limit triggers the independent first judgment?
2. Which track-record figure is shown, and how often is it refreshed?
3. Who owns the reason wording, AP or the model owner?
4. Is time per hold a target, or only monitored, so clerks are not pushed to rush?
