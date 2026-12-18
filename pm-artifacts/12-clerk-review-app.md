# Practice Clerk Review App: What It Shows and What It Is Missing

**Status:** Practice prototype on synthetic data. Not a production design. No model is funded.
**Data:** Synthetic development batch (`data/new_batch`, 5,000 invoices). The sealed final batch is not used. Vendor names are fictional.
**Code:** `app/score_queue.py` (scoring job), `app/index.html`, `app/app.js`, `app/style.css` (clerk screen)
**Related:** [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Clerk screen design](11-clerk-screen-design.md), [Phase V evaluation gate](08-phase-5-evaluation-gate.md)

## Decision requested

None. This prototype is evidence for two points the sponsor should know before any screen is specified:

1. **Screen requirements depend on the kind of model.** "Show the top 2 reasons" could not be met honestly by classifier v0.1.
2. **The prototype shows the Phase V result on the page:** every flag is a match rule in other words.

## What the prototype does

| Part | Plays the role of | What it does |
|---|---|---|
| `score_queue.py` | The overnight batch job | Scores all 5,000 invoices with classifier v0.1 at threshold 0.10, keeps the flagged ones, adds up to 2 plain-English reasons and writes `app/queue.json` |
| The browser page | The clerk's screen | Lists flagged invoices highest score first, with vendor, amount, score and reasons, plus Approve and Reject buttons |
| The decision log | The audit trail | Each click stores the invoice, decision, UTC time, model and threshold. Undo adds a row instead of erasing. **Download decisions (CSV)** exports the log |

**Approve** means release the hold and approve for payment. **Reject** means keep the hold and reject the invoice.

**Controls built in:**
- The answer key and vendor size never reach the page.
- Reasons come only from checks the model actually made, and only if a check raised the risk by at least 5 points.
- Reruns of the scoring job produce identical files.

## Results **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Invoices flagged | About 900 | 900 of 5,000 |
| Different risk scores | A handful | 3: 1.000 (475), 0.997 (394), 0.903 (31) |
| Invoices with two reasons | Most | None: all 900 show one reason |

| Reason shown | Invoices | Same as which match rule |
|---|---|---|
| Price more than 2.3% above the PO | 475 | Price rule (2% tolerance) |
| Billed more units than received | 425 | Quantity rule |

## What the results mean

1. **"Sorted by risk" is mostly a tie.** With only 3 scores, the order inside each group comes from the tie-break (larger amount first), not from the model.
2. **One decisive check per invoice.** The model is a 3-level decision tree. The second check on the quantity path moved risk by under 1 point, or lowered it, so showing it as a reason would mislead the clerk.
3. **The model repeats the rules.** Both reasons are existing match rules, and the match rules flag exactly the same 900 invoices on this batch: none flagged by the model alone, none by the rules alone. This matches the Phase V finding on the sealed batch.

## Gaps against the clerk screen design (artifact 11)

| Design element | In the prototype? |
|---|---|
| Plain reason tied to the documents | Partly: reason shown, but no PO, receipt and invoice side by side |
| Track record instead of a raw score | No: raw score shown, as requested for the prototype |
| Rules compared with the model | No |
| Supplier context | No |
| What the model does not know (model version, scoring time) | Partly: model and threshold in the header, no scoring time (left out so reruns are identical) |
| Easy disagreement with a reason code | Partly: one click, but no reason code |
| Independent first judgment on high-value holds | No |
| Evidence must be opened before Agree on model-only flags | Not needed: no model-only flags in this batch |
| Decision log kept centrally for audit | No: kept in one browser only |

## What production would need

1. A central, tamper-evident decision log, not browser storage.
2. Reason codes on every decision, which would create the label Phase II found missing.
3. The rules-versus-model column and a track record per risk band.
4. Sign-in, so each decision is tied to a named clerk.
5. A model that can give more than one meaningful reason, if two reasons stay a requirement.

## How to run it

From the project folder:

```
.venv/Scripts/python.exe app/score_queue.py
.venv/Scripts/python.exe -m http.server 8000 --directory app
```

Then open http://localhost:8000. The page must be served this way; opening `index.html` directly cannot load `queue.json`.
