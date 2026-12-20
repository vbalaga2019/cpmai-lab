# CPMAI lab: should AI triage accounts payable invoice holds?

> **A self-directed lab on synthetic data.** Every figure is made up or estimated. It practices the PMI-CPMAI method on a problem I know from ERP programs, not a client project.

## The problem

In an Oracle-style procure-to-pay process, invoices that fail the 3-way match (PO, receipt, invoice) go on hold, and AP clerks work each one by hand. About 18% of invoices land on hold. **Can AI cut that work, and is it worth paying for?**

## The baseline

- **About $79,000 a year of clerk review time,** ranging from $41,000 to $211,000 depending on minutes per hold.
- **A strong free alternative:** three match rules caught 899 of 900 exceptions in 5,000 invoices. Any AI must beat that by enough to cover its cost.

## Approach by CPMAI phase

| Phase | What I did | Gate decision |
|---|---|---|
| I, Business Understanding | One predictive question, cost baseline, 10-question sponsor challenge | Conditional go: $10,000 for data work, $50,000 build held back |
| II, Data Understanding | Feasibility check, 11-check quality scorecard (146 of 146 planted problems caught), labeling exercise | Close the hold triage model: Oracle never records whether a hold was chased, so the label does not exist |
| III, Data Preparation | Repeatable pipeline, date-based split, leakage, privacy and bias checks | Real project back to Phase II; practice modeling allowed |
| IV, Model Development | Decision tree, logistic regression, Claude prompts, messy-invoice test, all against the rules | Keep the rules; the $50,000 stays unspent |
| V, Model Evaluation | Seven acceptance criteria, a sealed test, savings by threshold, vendor size check, CFO challenge (role play) | No-go: the model ties with the rules and would lose about $15,000 a year (estimate) |

## Week 1 results

| Track | Result |
|---|---|
| Hold triage model | Closed at Phase II: no reliable label, and a free receiving fix removes the same holds |
| Exception detection model | Rules only: on a sealed final test, model and rules made identical calls on all 5,000 invoices |
| AI assistant for clerks | Phase I no-go: never pays back, about $5,200 a year net loss |

Two no-go decisions avoided about **$90,000 of builds** for about $10,000 of analysis (estimates).

## Is the model worth paying for?

![Net annual savings of the Day 5 model by threshold: a flat line at -$15,000, below today's match rules at $0](pm-artifacts/08-savings-by-threshold.png)

**No, at any threshold.** The model makes the same decisions as today's match rules, so it saves nothing and costs an estimated $15,000 a year to run. The $50,000 build is not in the chart. Moving the threshold from 0.10 to 0.90 changes no decisions, so the line is flat; 0.10 is marked only as a tie-break.

**A model can be 99.9% accurate and still not be worth buying.**

## The leakage lesson

A small model scored 99.7%. I then added, on purpose, a column AP only knows after investigating: the cause of the problem. The score rose to **100%**. On the day an invoice arrives that column is blank, and the same model **missed all 175 problem invoices**. A date-based split did not catch it.

**The better test score belonged to the worse model.** A perfect score is a reason to check, not to celebrate.

## Testing my own conclusions

- **Stress test.** My synthetic data let the 2% price rule win by design. With 25% overlap between real overcharges and agreed price rises, a decision tree made fewer mistakes overall but missed more overcharges. The winner then depends on what each mistake costs: a finance decision.
- **Sealed final test.** My first "unseen" batch got reused, so I sealed a new one with a decision rule committed before opening it once.
- **Reproducible.** A fresh clone reruns every script and reproduces every file byte for byte.

## What's next

- Test the rules on **a month of real invoices**, which decides the verdict.
- Take a harder practice dataset (disguised duplicates, freight and unit errors) through all six phases.

## Repo map

- `notebooks/`: numbered scripts, run in order; `ap_match.py` holds the match rules
- `pm-artifacts/`: go/no-go memos, data inventory, risks and controls
- [System and owner register](pm-artifacts/24-system-and-owner-register.md): every system and document, with its status and owner
- `app/`: practice clerk review screen
- `agent/`: practice invoice follow-up agent; nothing is sent without a person's approval
- `LEARNINGS.md`: every step, with my prediction, the answer and the gap
- `data/sealed/`: the sealed final test and its rules
