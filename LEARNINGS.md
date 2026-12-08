## Day 1

- **Rules decide, machine learning predicts, generative AI drafts, agents act.** The 3-way match stays a rule in Oracle; AI helps with the exceptions after the hold is placed.
- **Start with one CPMAI pattern.** For invoice exception triage, that is predictive analytics ("Will this hold clear without help?"). Anomaly detection ("Does this invoice look odd?") can come later.
- **Check the data before funding the build.** "No recorded action" does not mean nobody chased the hold, and a reason code of "Other" explains nothing. A conditional go pays for the data work first.

## Day 2

Synthetic data, so the gaps test my reasoning, not real suppliers.

| Question | My prediction | Result | Gap |
|---|---|---|---|
| Share of exceptions a plain 3-way match catches | Nearly all | 81% checking each invoice on its own; 100% with a repeat-invoice rule | **Missed the 19% that are duplicates** |
| Hardest cause to catch | Duplicates | Duplicates: all 175 passed the price and quantity checks | None |
| Share of exceptions from the worst 20 vendors | 40% | 38% | 2 points |
| Cause most likely to clear without help | Quantity short | Quantity short: 46% within three days (price 8%, duplicates 0%) | None, but more than half still did not clear in time |
| Use release date and reason to predict? | No, only known after release | A rule using the release date scored 96%, but could not work on the hold day | None |

- **My biggest gap: my first two answers did not fit together.** If duplicates slip past the match, the match cannot catch nearly all exceptions. Ask what a control compares: one invoice, or everything billed against the PO.
- **The right number can hide the wrong reason.** The worst 20 vendors cause 38% of exceptions but send 36% of invoices, so most of that is volume. Check the rate as well as the count.
