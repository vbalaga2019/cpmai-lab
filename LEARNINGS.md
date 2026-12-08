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
