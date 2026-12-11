# Decision Memo: Build, Buy, Prompt or Keep the Rules

**Methodology:** CPMAI Phase IV, Model Development
**Date:** 2026-12-11
**Status:** Draft for sponsor decision
**Follows:** [Phase III Gate](04-feature-list-and-readiness-gate.md)

> **Practice case.** The company is fictional and the data is synthetic. These scores test the method. They are not evidence for funding.

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm with the named owner. **[Judgment]** is a typical ERP pattern. **[Public source]** is linked below.

## Recommendation

**Keep the match rules for finding invoice exceptions. Do not build, buy or prompt for this job.** Nothing we tested found more problems than the rules without adding false alarms, and the rules cost nothing extra.

The $50,000 build budget **[Estimate]** stays unspent, and the real project stays in Phase II, as recommended at the last gate.

## What we tested

All four options judged the same 100 new invoices: 50 exceptions and 50 clean **[Practice data]**.

| Option | Exceptions caught, of 50 | Clean invoices wrongly held, of 50 |
|---|---|---|
| **Match rules** (today) | 49 | 0 |
| **Build:** classifier v0.1 | 49 | 0 |
| **Prompt, with AP's policy** | 49 | 0 |
| **Prompt, no policy** | 50 | 4 |

On the full batch of 5,000 new invoices, the rules and the classifier gave **the same answer on every invoice**: 1 of 900 exceptions missed, and 1 false alarm **[Practice data]**. The prompts were not run on the full batch.

**What the results mean**

- **The classifier relearned the rules.** It asks whether the price is too high and whether we received the goods. It put the price limit at 2.31%, not AP's 2%, because it can only estimate the policy from examples.
- **The written policy made the prompt work.** Without it, Claude held four invoices priced 0.5% to 1.0% over the PO, with overcharges from $6.72 to $95.00. With it, Claude made the same single mistake as the rules.
- **The extra catch was luck.** Without the policy, Claude held the duplicate everyone else missed (I02186, $11,779.20), but only because of a price gap within tolerance. It did not notice the duplicate.

### A second check gave the same answer

We repeated the prompt test on 50 invoices drawn at random from our original test set: 5 exceptions and 45 clean **[Practice data]**.

| Option | Exceptions caught, of 5 | Clean invoices wrongly held, of 45 |
|---|---|---|
| **Match rules** (today) | 5 | 1 |
| **Build:** decision tree | 5 | 1 |
| **Build:** logistic regression | 3 | 1 |
| **Prompt, with AP's policy** | 5 | 1 |
| **Prompt, no policy** | 5 | 1 |

- **Without a policy, Claude made up its own price limit.** It assumed about 2% in three batches of ten and about 1% in the other two. The same price gap could pass one day and be held the next.
- **With AP's policy, it stopped guessing.** All 50 decisions stayed the same, but they can now be checked against a limit AP approved. If we ever use a prompt, the policy must be in it, and AP must own it.
- **Every option wrongly held the same genuine bill** (I04725, $682.48), because an earlier bill on that PO had been resent. This is the gap described below.

## Options compared

| | Keep the rules | Build | Buy | Prompt, with policy |
|---|---|---|---|---|
| **Result** | 49 of 50, no false alarms | Same | Not tested | Same |
| **Cost** | No new software | $50,000 to build and $15,000 a year to run **[Estimate]**, borrowed from the hold-prediction case | About $2,000 to $50,000 or more a year **[Public source 1]**, often with setup and integration on top | About $400 to $700 a year in usage for 60,000 invoices **[Estimate]**, plus integration and support |
| **Speed** | Already running | Slowest to launch: needs labeled history **[Judgment]** | Contract, integration and supplier setup come first **[Judgment]** | Fastest to pilot, once privacy is approved **[Judgment]**. About 2 seconds an invoice **[Practice data]**, or 9 minutes of processing per working day **[Estimate]** |
| **Can AP explain a hold?** | Yes, by rule | Yes, for this small model | Depends on the product | It gives a reason, but the reason can be wrong |
| **When policy changes** | Change a setting | Relabel and retrain | Change a setting, if supported **[Judgment]** | Edit the prompt and retest |
| **Where invoice data goes** | Stays in Oracle | Stays in-house | To the supplier, if cloud-hosted | To the AI provider. Needs Data Protection Officer approval |
| **Lock-in** | None beyond Oracle | No supplier, but we depend on the people who can maintain it **[Judgment]** | Highest: workflows, history and contract **[Judgment]** | Low: the prompt is plain text we can move, but we must retest when the AI model changes **[Judgment]** |
| **Verdict** | **Recommended** | No gain | No case yet | No gain for this job |

**Price is not what rules out the prompt.** It is cheap to run, but it adds a data transfer, a supplier and a control to audit, and finds nothing extra.

**Using the prompt without a policy would be expensive.** At 4 false alarms in 50, it would add about 3,900 needless holds a year, or $44,000 of AP time if each takes 15 minutes **[Estimate]**. The sample is small, so the true figure could be about a quarter of that or more than double.

**Before buying anything, check what Oracle already does.** Oracle's documentation describes holds when billed price or quantity exceeds a set tolerance **[Public source 2]**. That page covers Oracle Cloud, so the Oracle Lead should confirm what our version does and which settings are on.

### The four methods we tested, side by side

"Build" could mean either of two models, so this table shows them separately. "Buy" is left out because we did not test a product.

| | Match rules (today) | Build: logistic regression | Build: decision tree | Prompt, with AP's policy |
|---|---|---|---|---|
| **Exceptions caught,** same 50 invoices **[Practice data]** | 5 of 5 | 3 of 5 | 5 of 5 | 5 of 5 |
| **Clean invoices wrongly held,** same 50 **[Practice data]** | 1 of 45 | 1 of 45 | 1 of 45 | 1 of 45 |
| **Exceptions caught,** 1,000 test invoices **[Practice data]** | 192 of 192 | 139 of 192 | 192 of 192 | Not run |
| **Clean invoices wrongly held,** 1,000 test invoices **[Practice data]** | 1 of 808 | 1 of 808 | 1 of 808 | Not run |
| **Time per invoice** **[Practice data]** | Under 1 millisecond | Under 1 millisecond | Under 1 millisecond | About 2.2 seconds one at a time, 0.6 in batches of 10 |
| **Cost at 60,000 invoices a year** **[Estimate]** | No new software | $50,000 to build, then $15,000 a year | $50,000 to build, then $15,000 a year | $400 to $700 a year in usage one at a time, $150 to $215 in batches of 10, plus integration and support (not estimated) |
| **Can AP explain a hold?** **[Judgment]** | **Strong:** names the rule that was broken | **Weaker:** many facts add up to a likelihood | **Strong:** a few yes/no questions, with limits learned from examples | **Medium:** gives a reason, but the reason can be wrong |

- **No method beats the rules on any row.** The decision tree and the prompt only tie with them on accuracy.
- **Logistic regression is the weaker build.** It missed 53 of 192 exceptions, all of them quantity shortages.
- **Speed does not decide this.** At 2.2 seconds each, a year of invoices is about 37 hours of unattended processing.

Times cover the decision only, not preparing the facts, which every method needs.

## The gap that remains

Every reliable option missed the same kind of error: **a bill resent under a new invoice number, for the same amount as an expected part-delivery.** The price, quantity and totals all look right.

The missing fact is which delivery the invoice is for. **A better model cannot supply it. A packing slip number on each invoice could.** Owner: AP Manager.

### Until we have packing slip numbers: a check AP can start now

The resent bill is paid, and then the supplier's genuine bill is held because the PO looks overbilled. **That hold is the warning.** If a clerk releases it as a false alarm, we pay twice: $11,779.20 in the case we traced (I02186, then I02220) **[Practice data]**.

Before releasing any quantity hold, the clerk:

1. **Compares every bill on the PO with the deliveries received.** More bills than deliveries means one may be extra.
2. **Asks the supplier which delivery each bill covers,** with the packing slip number.
3. **Checks whether the extra bill has been paid.** If not, stop it and release the genuine one. If so, agree in writing with the supplier to credit it or apply the payment to the genuine bill.

- **Owner:** AP Manager. It needs no new software, but it adds clerk time that we have not measured.
- **Measure:** the share of quantity holds released with the whole PO checked.
- **Limit:** it works only once the genuine bill arrives and is held. It limits the loss but does not stop the first wrong payment.

## A gap we found and closed: invoices with no PO

We added freight, per-box billing, missing POs and late receipts to a copy of the 5,000 new invoices. The rules had nothing to compare a no-PO invoice with, so they let it through. The classifier did the same.

| Match rules on messy invoices | Exceptions missed, of 900 | Clean invoices wrongly held, of 4,100 |
|---|---|---|
| Before | 52, of which 49 had no PO | 306 |
| **With "no PO means a person looks"** | **3** | **507** |

All counts are **[Practice data]**, but we chose how much mess to add (5% of invoices had no PO), so real numbers will differ.

**Decision needed from the AP Manager:** approve this rule. It adds 201 needless reviews to catch 49 problems, which pays off if a missed problem costs more than about $46 **[Estimate]**, at 15 minutes and $45 an hour.

**Why it matters for the recommendation:** run the rules on one month of real invoices before spending on any tool, and ask every vendor what their product does when the PO is missing.

## What would change this recommendation

| If this happens | Then consider | Owner |
|---|---|---|
| The rules, run on one month of real invoices, miss exceptions worth more than a model would cost | Reopen build and prompt | AP Manager |
| Packing slip numbers arrive only on scanned invoices or emails | Test a prompt that **reads the number from the document,** and let the rules decide. This suits an LLM better than checking arithmetic **[Judgment]**. Not tested | AP Manager |
| AP also needs invoice capture, approvals and payments | Get quotes for a full AP product. Exception finding alone does not justify one | Finance Controller |

## Limits of this evidence

- **The data favors the rules.** It was built around the problems they look for. Real invoices have freight, tax, unit mix-ups and missing POs.
- **The samples are small.** A single invoice separates 49 from 50 in the first test, and the second had only 5 exceptions. Neither shows that one option is better.
- **The mix in the first test is not normal.** Half the sample are exceptions, against 18% in the full batch. Do not quote these results as accuracy in live use.
- **Claude had tidy facts.** We gave it clean numbers, not scanned invoices. It saw each invoice once per prompt in each test, so we have not tested whether it repeats its answers.
- **Only one AI model was tested,** Claude Opus 5.5. "Buy" was researched, not tested.

## Sponsor decision

- [ ] **Keep the match rules, and work on the delivery check (recommended)**
- [ ] Build the classifier
- [ ] Get quotes to buy
- [ ] Pilot the prompt
- [ ] Other

| Role | Name | Decision | Date |
|---|---|---|---|
| Executive Sponsor | | | |
| Finance Controller | | | |
| AP Manager | | | |

## Sources

1. [Quadient: How much does AP automation cost in 2026?](https://www.quadient.com/en/blog/how-much-does-ap-automation-cost-2026) Quadient sells this type of software, so treat the range as a guide and get quotes. We read the range in a search summary and could not open the page to confirm it.
2. [Oracle: Invoice Tolerances](https://docs.oracle.com/en/cloud/saas/financials/26b/fappp/invoice-tolerances.html)
3. [Anthropic: Pricing](https://platform.claude.com/docs/en/about-claude/pricing). Claude Opus 5.5 costs $4 per million input tokens and $20 per million output tokens. The low end of our usage range applies those prices to the tokens we measured. The high end is the cost our test tool reported.

**Evidence:** `notebooks/11_new_test_batch.py`, `12_classifier.py`, `13_llm_comparison.py` and `14_messy_invoices.py`. The 1,000-invoice scores are from `06_model_v01.py`. Claude's 200 answers are in `data/new_batch/llm_answers.csv`. For the second check, `07_llm_compare.py` prints the 50 invoices, and Claude's answers are in `data/test50_llm_answers.csv` (no policy) and `data/test50_llm_answers_policy.csv` (with policy).
