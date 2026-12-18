# Practice Clerk Review App: What It Shows and What It Is Missing

**Status:** Practice prototype on synthetic data, version 3. Not a production design. No model is funded.
**Data:** Synthetic development batch (`data/new_batch`, 5,000 invoices). The sealed final batch is not used. Vendor names are fictional.
**Code:** `app/score_queue.py` (scoring job), `app/index.html`, `app/app.js`, `app/style.css` (clerk screen)
**Related:** [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Clerk screen design](11-clerk-screen-design.md), [Phase V evaluation gate](08-phase-5-evaluation-gate.md)

## Decision requested

None. This prototype is evidence for three points the sponsor should know before any screen is specified:

1. **Screen requirements depend on the kind of model.** "Show the top 2 reasons" could not be met honestly by classifier v0.1.
2. **The prototype shows the Phase V result on the page:** every flag is a match rule in other words.
3. **The sort, the evidence and the supplier view did more for the clerk than the model did.** Sorting by dollars at risk puts two-thirds of the money in the first 50 of 900 rows, the PO and receipt figures let a clerk decide without leaving the screen, and grouping by supplier shows that 20 of 100 suppliers hold 86% of the money. None of these needs a model.

## What the prototype does

| Part | Plays the role of | What it does |
|---|---|---|
| `score_queue.py` | The overnight batch job | Scores all 5,000 invoices with classifier v0.1 at threshold 0.10, keeps the flagged ones, adds up to 2 plain-English reasons, the PO and receipt figures and the dollars at risk, and writes `app/queue.json` |
| The browser page | The clerk's screen | Lists flagged invoices with the most money at risk first. Each row shows vendor, dollars at risk, amount, score, reasons and the PO and receipt figures, with mismatches in red. A **Group by supplier** switch shows one header per supplier instead |
| The decision log | The audit trail | Each decision stores the invoice, action, reason code, UTC time, model and threshold. Undo adds a row instead of erasing. **Download decisions (CSV)** exports the log |

**Actions.** Every decision needs a reason code; Confirm stays disabled until one is picked.

| Action | Meaning | Reason codes |
|---|---|---|
| Approve | Release the hold and pay | Buyer confirmed the new price; goods now received in full; within policy after review; other |
| Send to buyer | Keep on hold and ask the buyer | Confirm price or amend the PO; confirm goods received; confirm price and receipt; other |
| Reject | Return the invoice to the supplier | Wrong price, request a credit; billed for goods not delivered; duplicate; no valid PO; other |

**Dollars at risk** = price above the PO on every unit billed, plus units billed but still not received, at the agreed price. An invoice with both problems is not counted twice. Receipts are counted **up to now**, because many goods arrive after the bill.

**Two views of the receipts.** The screen shows units received by the invoice date (what the model saw) and units received now (what the clerk can check). Leakage rules limit what a model learns from, not what a person checks. When later receipts cover a shortage, the row says so in green.

**Supplier view (version 3).** Each supplier header shows dollars at risk, invoices flagged, how many are over the PO price and how many are still short of receipts, and how many are left to decide. Suppliers with the most money at risk come first; click a header to open its invoices. Decisions are still made one invoice at a time, with a reason code: there is no bulk approve or reject, because bulk clicks are how rubber-stamping starts.

**Controls built in:**
- The answer key and vendor size never reach the page.
- Reasons come only from checks the model actually made, and only if a check raised the risk by at least 5 points.
- Reruns of the scoring job produce identical files.
- The decision log is versioned. Version 1 "Reject" meant "keep on hold"; version 2 means "return to supplier", so the old decisions are kept apart rather than mixed in.

## Results, version 1 **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Invoices flagged | About 900 | 900 of 5,000 |
| Different risk scores | A handful | 3: 1.000 (475), 0.997 (394), 0.903 (31) |
| Invoices with two reasons | Most | None: all 900 show one reason |

| Reason shown | Invoices | Same as which match rule |
|---|---|---|
| Price more than 2.3% above the PO | 475 | Price rule (2% tolerance) |
| Billed more units than received | 425 | Quantity rule |

- **"Sorted by risk" was mostly a tie.** With only 3 scores, the order came from the tie-break (larger amount first), not from the model.
- **One decisive check per invoice.** The model is a 3-level decision tree. The second check on the quantity path moved risk by under 1 point, or lowered it, so showing it as a reason would mislead the clerk.
- **The model repeats the rules.** The match rules flag exactly the same 900 invoices on this batch: none flagged by the model alone, none by the rules alone. This matches the Phase V finding on the sealed batch.

## Clerk test of version 1

Ten invoices were worked as a clerk would, from the top of the queue. All ten were price holds, and all ten were rejected to keep the money from going out. Main problems found:

1. Two buttons did not match the real action ("send to buyer"), so "reject" recorded the wrong thing.
2. The PO price, billed price and received quantity were not on the screen.
3. Sorting by invoice amount did not follow the money at risk.
4. The same suppliers kept appearing (Falcon Group 3 times in 10) with no grouping.
5. The score was 1.000 on every row and gave no help.

Version 2 fixed the first three. Version 3 fixed the fourth.

## Results, version 2 **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Old top-10 price holds still in the top 10 | 3 | 3 |
| Rows with $0 at risk | 300 | 288 |
| Total at risk across the queue | $40,000 | $1,009,863 |

| Source of the dollars at risk | Invoices | At risk |
|---|---|---|
| Price above the PO | 475 | $535,000 (median $313) |
| Goods still not received | 72 | $471,000 |

- **A few large items carry the total.** The top 10 rows hold 41% of the dollars at risk, the top 50 hold 66%.
- **A third of the queue needs no investigation.** 353 of 425 quantity holds had their goods arrive after the invoice. This is the Phase II receiving-fix finding, now visible on the clerk's screen.
- **"At risk" is not money lost.** It is what is billed beyond what the PO and receipts support. Buyers will confirm some prices.
- **The model can name the wrong problem.** 40 flagged invoices bill more units than the PO ordered, for example 43,000 against 21,500, which looks like a resent bill. The screen says "billed more than received" because the tree never uses the duplicate check.

## Results, version 3: supplier view **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Suppliers in the grouped view (of 100) | 60 | All 100 (1 to 26 flagged invoices each, median 7) |
| Falcon Group first by dollars at risk? | Yes | No, third ($98,000). Birch Trading is first ($118,000) |
| Top supplier mostly price or quantity? | Mostly price | By count, price (22 of 26 invoices). By dollars, quantity ($68,000 of $118,000) |

| Supplier | Flagged | At risk | Over PO price | Goods not received |
|---|---|---|---|---|
| Birch Trading | 26 | $117,573 | $49,308 | $68,265 |
| Cedar Distribution | 14 | $113,632 | $7,630 | $106,002 |
| Falcon Group | 24 | $98,241 | $90,462 | $7,779 |
| Harbor Partners | 26 | $76,405 | $66,327 | $10,078 |
| Granite Industrial | 24 | $68,907 | $68,907 | $0 |

- **Grouping does not shorten the list; ranking does.** Every supplier has a hold, but the top 10 of 100 suppliers hold 70% of the dollars at risk and the top 20 hold 86%.
- **The first page is not the whole picture.** Falcon led the top 10 rows; Birch leads across all its invoices.
- **Counting invoices and counting dollars can give opposite answers.** Ask which one the decision needs.
- **The split tells the clerk whom to call.** Price problems go to the supplier; goods not received go to the receiving dock.
- **For the Track 3 supplier report:** look first at the 20 suppliers that hold most of the money.

## Gaps against the clerk screen design (artifact 11)

| Design element | In version 3? |
|---|---|
| Plain reason tied to the documents | Yes: reason plus PO price, billed price, ordered, billed and received units, mismatches in red |
| Track record instead of a raw score | No: raw score shown, as requested for the prototype |
| Rules compared with the model | No |
| Supplier context | Partly: invoices grouped by supplier with totals, but no history of how past holds ended |
| What the model does not know (model version, scoring time) | Partly: model and threshold in the header, no scoring time (left out so reruns are identical) |
| Easy disagreement with a reason code | Yes: three actions, reason code required |
| Independent first judgment on high-value holds | No |
| Evidence must be opened before Agree on model-only flags | Not needed: no model-only flags in this batch |
| Decision log kept centrally for audit | No: kept in one browser only |

## What production would need

1. A central, tamper-evident decision log, not browser storage.
2. Sign-in, so each decision is tied to a named clerk.
3. Receipts refreshed at each nightly run, so "received now" and dollars at risk stay current.
4. Supplier history: how past holds with the same supplier ended, and who resolved them.
5. A duplicate check shown as its own reason, so a resent bill is not called a quantity problem.
6. The rules-versus-model column and a track record per risk band.
7. One time zone for the screen and the CSV. Today the screen shows local time and the CSV records UTC, which can fall on the next day.
8. A model that can give more than one meaningful reason, if two reasons stay a requirement.

## How to run it

From the project folder:

```
.venv/Scripts/python.exe app/score_queue.py
.venv/Scripts/python.exe -m http.server 8000 --directory app
```

Then open http://localhost:8000. The page must be served this way; opening `index.html` directly cannot load `queue.json`.
