# Practice Clerk Review App: What It Shows and What It Is Missing

**Status:** Practice prototype on synthetic data, version 12. Not a production design. No model is funded.
**Data:** Synthetic development batch (`data/new_batch`, 5,000 invoices). The sealed final batch is not used. Vendor names are fictional.
**Code:** `app/score_queue.py` (scoring job), `app/index.html`, `app/app.js`, `app/style.css` (clerk screen)
**Related:** [Human-in-the-loop design](09-hitl-design-invoice-triage.md), [MLOps and change management](10-mlops-and-change-management.md), [Clerk screen design](11-clerk-screen-design.md), [Phase V evaluation gate](08-phase-5-evaluation-gate.md)

## Decision requested

None. This prototype is evidence for seven points the sponsor should know before any screen is specified:

1. **Screen requirements depend on the kind of model.** "Show the top 2 reasons" could not be met honestly by classifier v0.1.
2. **The prototype shows the Phase V result on the page:** every flag is a match rule in other words, and the model-versus-rules column reads "Both" on all 900 rows.
3. **The sort, the evidence, the supplier view and the duplicate rule did more for the clerk than the model did.** Sorting by dollars at risk puts two-thirds of the money in the first 50 of 900 rows, the PO and receipt figures let a clerk decide without leaving the screen, grouping by supplier shows that 20 of 100 suppliers hold 86% of the money, and the duplicate rule names 40 possible duplicates the model labeled as quantity problems. None of these needs a model.
4. **A free setup change at invoice entry would stop 22 of the 40 possible duplicates.** All 22 differ from the earlier bill only in number format (INV53942 against INV-53942), so an exact-match duplicate check lets them through. Comparing invoice numbers by their digits would not.
5. **Put the free alternative next to the model on the same screen.** If the two never disagree, the model adds nothing. A threshold moved outside the approved range shows up at once as "Rules only" rows: at 0.95, 31 real holds worth $84,302 would be missed by the model and caught only by the rules.
6. **Show how many past cases sit behind every track record.** The Medium band's record is 7 of 7 (100%), which on 7 cases means anything from 59% to 100%. A percentage without its count can mislead as much as a raw score.
7. **Evidence on the screen does not make a review a control.** In a 20-invoice test, one reviewer took the right action on 8, at a median of 9 seconds each, with the evidence in view. Following the model's flag every time would have scored 11. Clerks need training, time and a pass mark before go-live.

## What the prototype does

| Part | Plays the role of | What it does |
|---|---|---|
| `score_queue.py` | The overnight batch job | Scores all 5,000 invoices with classifier v0.1 at threshold 0.10 and with today's match rules, keeps those either one flags, adds up to 2 plain-English reasons, the PO and receipt figures and the dollars at risk, and writes `app/queue.json` |
| The browser page | The clerk's screen | Lists flagged invoices with the most money at risk first. Each row shows vendor, dollars at risk, amount, a risk band with its track record, reasons and the PO and receipt figures, with mismatches in red. A **Group by supplier** switch shows one header per supplier instead |
| The decision log | The audit trail | Each decision stores the invoice, action, reason code, UTC time, local time with its offset, time zone, model and threshold. Undo adds a row instead of erasing. **Download decisions (CSV)** exports the log |

**Actions.** Every decision needs a reason code; Confirm stays disabled until one is picked.

| Action | Meaning | Reason codes |
|---|---|---|
| Approve | Release the hold and pay | Buyer confirmed the new price; goods now received in full; within policy after review; other |
| Send to buyer | Keep on hold and ask the buyer | Confirm price or amend the PO; confirm goods received; confirm price and receipt; other |
| Reject | Return the invoice to the supplier | Wrong price, request a credit; billed for goods not delivered; duplicate; no valid PO; other |

**Dollars at risk** = price above the PO on every unit billed, plus units billed but still not received, at the agreed price. An invoice with both problems is not counted twice. Receipts are counted **up to now**, because many goods arrive after the bill.

**Two views of the receipts.** The screen shows units received by the invoice date (what the model saw) and units received now (what the clerk can check). Leakage rules limit what a model learns from, not what a person checks. When later receipts cover a shortage, the row says so in green.

**Supplier view (version 3).** Each supplier header shows dollars at risk, invoices flagged, how many are over the PO price and how many are still short of receipts, and how many are left to decide. Suppliers with the most money at risk come first; click a header to open its invoices. Decisions are still made one invoice at a time, with a reason code: there is no bulk approve or reject, because bulk clicks are how rubber-stamping starts.

**Duplicate check (version 4).** The pipeline's duplicate rule (`05_prepare.py`, unchanged) marks an invoice when the same supplier bills either the same amount within 60 days with the PO now billed beyond its order, or the same invoice-number digits. For each one, the scoring job names the earlier invoice it seems to copy, searching all 5,000 invoices. The screen shows it in its own box above the model's reasons, labeled "Duplicate check (rule, not the model)", because the model never uses this check. Supplier headers count possible duplicates.

**Model vs rules column (version 5).** Each row shows a tag (Both, Model only or Rules only), the model's call and the match rules the invoice breaks: price over 2%, billed more than received, possible duplicate, no PO. The queue includes every invoice either one flags; keeping only the model's flags would hide anything the rules catch and the model misses. The summary line and the supplier headers count disagreements.

**Track record instead of a raw score (version 6).** Each row shows a band (High: score 0.95 and up; Medium: 0.10 to 0.95; Rules only: the model passed it) and how flags in that band turned out on past invoices, for example "757 of 763 past flags were real problems (99%)". The history is the original 5,000 invoices, whose outcomes are known, scored with the Day 5 test: the same model recipe trained on earlier invoices flags later ones it has not seen, over 5 time slices. The answer key of the batch being scored is never used. The raw score stays in `queue.json` and the CSV for audit. A band with no history says "No past flags in this band yet". Since version 8, a band with fewer than 30 past flags **[Judgment]** also shows "Too few past cases to judge" in orange: on today's queue, all 31 Medium rows (7 of 7 past flags) carry it, and no High row does.

**One clock for audit, the clerk's clock beside it (version 7).** UTC is the official audit time, because it never shifts with daylight saving or location. Each decision also records the clerk's local time with its offset and time zone at the moment of deciding, so a clerk who travels still gets the right times. The screen shows local time with the zone name (for example 11:04:37 PM EST); the CSV has `decided_at_utc`, `decided_at_local` and `time_zone`; the CSV file is named by the clerk's local date. Tested with a late-evening decision: the screen and the local column match, and both point to the same moment as the UTC time.

**Controls built in:**
- The answer key and vendor size never reach the page.
- Reasons come only from checks the model actually made, and only if a check raised the risk by at least 5 points.
- Reruns of the scoring job produce identical files.
- The rules on screen come from `notebooks/ap_match.py`, the one copy every script uses. The scoring job stops if its rule-by-rule breakdown ever disagrees with that file.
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

Version 2 fixed the first three. Version 3 fixed the fourth. Version 4 added the duplicate check, found while testing version 2. Version 5 added the model-versus-rules column. Version 6 replaced the raw score with a track record, fixing the fifth.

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

## Results, version 4: duplicate check **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Caught by invoice number vs amount | 20 and 20 | 22 and 18 |
| Dollars at risk on possible duplicates | Under $100,000 | $144,334 |
| Suppliers with at least one | 30 | 35 |

- **A duplicate puts the whole bill at risk.** The 40 possible duplicates are 4% of the holds but 14% of the dollars at risk: about $3,600 each, against about $1,100 for a typical hold.
- **The model labeled all 40 as quantity problems** ("billed more than received"), because the tree never uses the duplicate check.
- **Every finding names the earlier invoice**, from the same supplier in all 40 cases, so a clerk can check it in seconds.
- **Spread across 35 suppliers, this is a gap in invoice entry, not a few bad suppliers.** All 22 number matches differ only in format, so an exact-match check misses them.

## Results, version 5: model vs rules **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Both, Model only, Rules only at threshold 0.10 | 900, 0, 0 | 900, 0, 0 |
| Rules only at threshold 0.95 (what-if, not saved) | 31 | 31: $84,302 at risk, 17 still short of receipts today |

| Rules broken | Invoices |
|---|---|
| Price over 2% | 475 |
| Billed more than received | 385 |
| Billed more than received and possible duplicate | 40 |

- **The Day 7 flat line has a cliff just past the tested range.** From 0.10 to 0.90 the model and the rules make the same calls. At 0.95 the model drops the 31 quantity holds billed more than 56 days after the PO.
- **The column is an early warning for threshold changes.** Orange "Rules only" rows would appear the first morning after a bad change, the signal the MLOps stop rules (artifact 10) need.

## Results, version 6: track record **[Practice data]**

| Question | Predicted | Result |
|---|---|---|
| Share of past High flags that were real problems | 99% | 99% (757 of 763) |
| Medium band: better or worse than High, on how many flags | Worse, about 30 | Better on paper: 7 of 7 (100%), on only 7 flags |

| Band | Invoices on today's queue | Past record | Plausible true rate (95%) |
|---|---|---|---|
| High | 869 | 757 of 763 | 98.3% to 99.7% |
| Medium | 31 | 7 of 7 | 59% to 100% |
| Rules only | 0 | No past flags | — |

- **A band's name comes from the score; its record comes from history.** Here they disagree: "Medium" sounds less risky, yet every past Medium flag was a real problem.
- **A band can be common now and rare in the past.** Today has 31 Medium invoices; the history had 7. The record is thinnest exactly when the clerk needs it.
- **Done in version 8:** when a band has fewer than 30 past flags, the screen adds "Too few past cases to judge".

## Results, version 9: clearer reasons and the price gap **[Practice data]**

Two confusions found by reading the screen against its own data, fixed in wording and display only. The model, the rules and the queue are unchanged.

| Before | After |
|---|---|
| "Price is 14.9% above the PO price (model's limit 2.3%)" | "Price is 14.9% above the PO price. The match rule allows 2%." |
| "Billed 4 more units than were received", even when the goods have since arrived | "When invoiced, billed 4 more units than had been received" ("1 more unit" when there is one) |
| PO price and billed price, gap left to the clerk | A third cell: "Over by $6.81 a unit (14.9%), $48,759.60 on this invoice" |
| Every price above the PO in red | Red only when it breaks the 2% rule; grey with "(within the 2% allowed)" otherwise |

| Question | Predicted | Result |
|---|---|---|
| Rows with the "Over by" line | 475 | 557: 475 break the 2% rule (red), 82 are over the PO but within it (grey) |
| Quantity reasons on rows where the goods have since arrived | 350 | 353 of 425 |

- **Two limits on one screen invite "which one applies?"** The tree's own split (2.3%) is a model detail. The clerk works to the 2% policy, and every price the tree flags is above 2% too, so the new sentence stays true.
- **A reason must say when it was true.** 353 of 425 quantity reasons used to read as a live problem on rows whose evidence said the goods had arrived.
- **Colour carries meaning.** Red for a gap the policy allows made 82 rows look like overcharges.
- **Open question for the Finance Controller:** dollars at risk still count every cent above the PO price, including the $5,282 on the 82 grey rows. Whether allowed gaps belong in "at risk" is a policy definition, so it was not changed.

## Results, version 10: today's header **[Practice data]**

A row of tiles under the title: invoices left to decide (of 900), approved today, sent to buyer today, rejected today, and estimated hours saved today. "Sent to buyer" was added so the counts add up to the queue. "Today" is the clerk's local date. Undone decisions drop out.

**How hours saved is measured, not assumed.** For each decision made today and still standing: 15 baseline minutes per exception **[Estimate]**, read from `config/baseline_cost.toml`, minus the minutes actually spent. Minutes spent is the gap since the clerk's previous action, capped at 15 so a break never counts as work. The first action of the day has nothing to measure from, so it counts as no saving. The tile is labelled "[Estimate, practice timing]", and its hover note says it is not a business figure.

| Question | Predicted | Result |
|---|---|---|
| Hours saved for 10 decisions in about 5 minutes (30 seconds apart) | 2.4 | 2.2: 9 measured decisions × 14.5 minutes; the first counts as no saving |

- **The arithmetic is right, but the inputs are weak.** The 15 minutes is unconfirmed, and fast practice clicks are not a clerk checking evidence.
- **A number on a header becomes a target.** The quickest way to raise "hours saved" is to stop reading the evidence, which is rubber-stamping.
- **Before it is reported:** the AP Manager confirms the baseline minutes, and real clerk timing replaces practice clicks.

## Version 11: a clerk test built to contain disagreements **[Practice data]**

**Why it was needed.** The 10 decisions from the version 1 test were checked against the answer key: all 10 were model flags, all 10 were rejected, and all 10 were right. That proves nothing. They were price holds, where the model, the match rule and the answer key measure the same fact, and the decisions were made 0.3 seconds apart, about 3 seconds for all 10, on a screen that did not yet show the PO price.

**What version 11 adds.** A test mode: `?queue=test20` opens 20 invoices from the 900-invoice queue in random order. The model flags all 20, and the sample is built so that a careful clerk should overrule it on some of them, for example a quantity hold whose goods have since arrived. The test mode:

- **Has a right action for each invoice, fixed before anyone works the test,** in `data/clerk_test20_key.csv`. The key sits outside the app folder, so the page cannot serve it (checked: the browser gets "not found"). The mix was kept out of this document until the test had been worked.
- **Keeps the test apart.** It has its own decision log in the browser and its own CSV name (`decisions-test20-<date>.csv`), so test clicks never mix with the main queue. Only queue names on a fixed list are accepted from the address.
- **Is scored by `notebooks/32_clerk_test_score.py`,** which reports the clerk right against the model right, where they disagreed and who was right, results by kind of hold, and seconds per decision. Under 20 seconds **[Judgment]** is counted as too fast to have checked the evidence.

### Results of the 20-invoice test (December 18, 2026)

One reviewer, the project's program manager, worked all 20 invoices. No predictions were recorded beforehand.

| Measure | Result | Clerk sign-off standard ([artifact 13](13-deployment-and-support-plan.md)) |
|---|---|---|
| Right actions | **8 of 20** | 18 of 20: not met |
| Correct overrules where the model was wrong | **6 of 9** | All: not met |
| Median time per decision | **9 seconds**; 18 of 19 timed decisions were under 20 | At least 20 seconds: not met |
| Following the model's flag every time (never approve) | 11 of 20 | For comparison |
| Overruled the model (approved) | 13 times: 6 right, 7 wrong | For comparison |

| Kind of hold | Right action | Right |
|---|---|---|
| Goods arrived since the invoice | Approve | 6 of 8 |
| Goods still not received | Reject or send to buyer | 1 of 2 |
| Price more than 2% over the PO | Reject or send to buyer | 1 of 6 |
| True duplicate | Reject | 0 of 3 |
| Duplicate flag on a genuine invoice | Approve | 0 of 1 |

- **Price holds were the main weakness.** Five of 6 were approved, three of them with the reason "Goods now received in full". Receiving the goods does not settle a price difference.
- **The 7 wrong approvals carried $5,966 at risk.** One invoice (I02812) held $4,996 of it: it was sent to the buyer, then undone and approved.
- **Not every wrong action would have cost money.** Two of the 3 true duplicates were sent to the buyer, so they stayed on hold and unpaid.
- **A right action can carry a wrong reason.** Price hold I02040 was rejected as a duplicate. It counts as right, but a future model trained on reason codes would learn the wrong cause.
- **One answer is arguable.** The screen makes I02220 look like a duplicate (2,160 units billed, 1,440 received), but the key says it is genuine. The scoring rule was fixed before the test, so the score stays at 8.

**What this does not show.** It is one person, 20 invoices chosen to contain disagreements, and practice data. It says nothing about how often trained AP clerks would be wrong. It also cannot separate the causes: speed, lack of training and screen wording may all have played a part.

**What to do about it.** Train on the two rules missed most (a price gap needs the buyer or a credit; a duplicate goes back to the supplier), then retest with 20 different invoices, because the answers to these are now known.

**Found along the way: the download needed a message.** Version 11 exported an empty file without warning and confirmed nothing after a download. Version 12 fixes this (below).

Decision log: `data/clerk_test20_decisions.csv`. Answer key: `data/clerk_test20_key.csv`. Score it again with `.venv/Scripts/python.exe notebooks/32_clerk_test_score.py data/clerk_test20_decisions.csv`.

## Version 12: the download says what it contains **[Practice data]**

| When the clerk clicks download | What the app does |
|---|---|
| All invoices decided | Exports the log and says how many were decided |
| Some still undecided | Exports the log, with a warning that counts the undecided invoices |
| Nothing recorded | Creates no file and says so |

- **Warn, do not refuse.** Refusing until all the work is done would leave finished decisions stuck in one browser.
- **It says "sent to your browser", not "saved".** A web page cannot tell whether the browser kept the file, so the clerk is asked to check.
- **The message clears at the next decision or undo,** because the last export is then out of date.
- **This does not replace a central log.** It makes an unfinished or missing export visible to the clerk, not to the AP lead or an auditor.

## Gaps against the clerk screen design (artifact 11)

| Design element | In version 12? |
|---|---|
| Plain reason tied to the documents | Yes: reason plus PO price, billed price and the gap, ordered, billed and received units; rule breaks in red, gaps the rule allows in grey |
| Track record instead of a raw score | Yes: band and past record with counts; raw score kept only in the file and CSV |
| Rules compared with the model | Yes: a tag and the rules broken on every row, with disagreements counted |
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
5. Invoice numbers compared by their digits at entry, so retyped duplicates are stopped before they reach the queue.
6. A track record built from real logged outcomes and refreshed each month, keeping the too-few-cases warning.
7. The official UTC time stamped by the server, not the clerk's computer, so a wrong or changed PC clock cannot alter the audit trail.
8. A model that can give more than one meaningful reason, if two reasons stay a requirement.

## How to run it

From the project folder:

```
.venv/Scripts/python.exe app/score_queue.py
.venv/Scripts/python.exe -m http.server 8000 --directory app
```

Then open http://localhost:8000. For the 20-invoice clerk test, run `.venv/Scripts/python.exe notebooks/31_clerk_test_setup.py` once, open http://localhost:8000/?queue=test20, and score the downloaded CSV with `notebooks/32_clerk_test_score.py`. The page must be served this way; opening `index.html` directly cannot load `queue.json`.
