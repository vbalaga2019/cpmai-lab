## Day 1

- **Rules decide, machine learning predicts, generative AI drafts, agents act.** The 3-way match stays a rule in Oracle; AI helps with the exceptions after the hold is placed.
- **Start with one CPMAI pattern.** For invoice exception triage, that is predictive analytics ("Will this hold clear without help?"). Anomaly detection ("Does this invoice look odd?") can come later.
- **Check the data before funding the build.** "No recorded action" does not mean nobody chased the hold, and a reason code of "Other" explains nothing. A conditional go pays for the data work first.

## Day 2

Synthetic data, so the gaps test my reasoning, not real suppliers. I made most predictions on version 1 of the data. Version 2 added what an AP clerk would expect: consistent invoice numbers, realistic amounts and dates, early invoices and partial billing. Version 3, the current data, cut duplicates from 3.5% to a more realistic 0.8% of invoices and kept 900 exceptions.

| Question | My prediction | Version 1 | Version 2 | Gap |
|---|---|---|---|---|
| Share of exceptions a plain 3-way match catches | Nearly all | 81% checking each invoice on its own | 99.7% with a running match (total billed against total received) | **Right only if the match tracks the running total** |
| Hardest cause to catch | Duplicates | Duplicates: all 175 passed the price and quantity checks | Duplicates: the only cause the running match missed (3 of 175) | None |
| Share of exceptions from the worst 20 vendors | 40% | 38% | 38% | 2 points |
| Cause most likely to clear without help | Quantity short | 46% within three days | 55% within three days | None, but many still did not clear in time |
| Use release date and reason to predict? | No, only known after release | Cheating rule scored 96% | Cheating rule scored 99% | None |
| Real duplicates in every 10 flagged by "same PO, quantity and price" | 5 | 10 | 3 | **Too hopeful by 2 in 10** |
| Share of those flags that are right with only 40 duplicates | 10% | Not tested | 9% (version 3) | 1 point |

- **My biggest gap: my first two answers did not fit together.** If duplicates slip past the match, the match cannot catch nearly all exceptions. Ask what a control compares: one invoice, or everything billed against the PO.
- **The right number can hide the wrong reason.** The worst 20 vendors cause 38% of exceptions but send 36% of invoices, so most of that is volume. Check the rate as well as the count.
- **A perfect score can mean the test was too easy.** The same duplicate rule went from 100% right to 32% right once orders could be billed in equal parts. Show a data sample to the people who do the work before showing results.
- **The rarer the problem, the more false alarms per catch.** The same rule fell from 32% right to 9% right with no change to its logic. Ask how common the problem was in the test data, because a rate that is too high flatters the tool.

## Day 3

Synthetic data again, so these numbers test my reasoning, not a real AP team.

**Three things I learned**

- **A late receipt is not always late posting.** A later receipt covered 91% of quantity-received holds, but same-day posting could remove at most 52%. The rest were invoices that beat the goods, or had no later receipt to cover them. Compare the dock date with the posting date before asking Receiving to change.
- **Judge a control by holds removed and dollars let through, together.** A 5% price tolerance removes 78 holds but lets $40,402 through. Keeping 2% and passing anything up to $50 over the PO price removes 69 and lets $1,729 through.
- **Check that the benefit is real work saved.** The model finds holds nobody chases, so the $40,500 a year of "staff time freed" was never there. Without it, payback is 2.9 years at best, and 20 years if only half the discounts are recovered.

**The prediction I got wrong**

I said raising the price tolerance from 2% to 5% would remove 40% of price holds. It removed **16%** (78 of 475). I had not asked how the price differences were spread: here they run evenly from 3% to 15%, so few sit under 5%. Real ones may bunch up lower, so check the spread first.

**Exception rate (5,000 invoices)**

| Hold reason | Invoices | Share of all invoices | Share of holds |
|---|---|---|---|
| Price | 475 | 9.5% | 53% |
| Quantity received | 386 | 7.7% | 43% |
| Quantity ordered | 42 | 0.8% | 5% |
| **Total on hold** | **903** | **18.1%** | **100%** |

The true exception rate is 18.0% (900 invoices). The match caught 899, missed one duplicate, and held 4 good invoices because of duplicates. Shares are rounded.
