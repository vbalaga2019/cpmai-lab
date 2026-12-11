# Memo: Build, Buy, Prompt or Rules Only

**To:** Executive Sponsor, Finance Controller, AP Manager
**Methodology:** CPMAI Phase IV, Model Development
**Date:** 2026-12-11
**Status:** Draft for sponsor decision
**Evidence and sign-off:** [Decision memo with full test results](05-build-buy-prompt-decision.md)

> **Practice case.** The company is fictional and the data is synthetic. These results test the method. They are not evidence for funding.

**Labels:** **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm. **[Judgment]** is our opinion.

## Decision needed

**How should AP find invoices that need a person to look before we pay?** The choice is whether to spend money on AI for this, or keep the match rules we already run.

**Recommendation: rules only.** Nothing we tested beat them, so the $50,000 build budget **[Estimate]** stays unspent.

## Options

| Option | What it means | What we know |
|---|---|---|
| **Build ML** | Train our own model on past invoices | The best model, a decision tree, tied with the rules. $50,000 to build, then $15,000 a year **[Estimate]** |
| **Buy an AP tool** | License a vendor's product | **Not tested.** About $2,000 to $50,000 or more a year, from a vendor's published range we could not confirm |
| **Prompt an LLM** | Send each invoice's facts and our AP policy to an AI service | Tied with the rules. About $400 to $700 a year in usage **[Estimate]**, plus integration and support we have not estimated |
| **Rules only** | Keep checking price, quantity and duplicates against the PO | Already running, no new software |

On 100 new invoices, build, prompt and rules each caught 49 of 50 exceptions and wrongly held no clean ones **[Practice data]**.

## Trade-off matrix

Scores run from 1 (worst for us) to 5 (best for us). They are **[Judgment]**, informed by the tests where we have them.

| | Build ML | Buy AP tool | Prompt LLM | Rules only |
|---|---|---|---|---|
| **Accuracy** | 4 | 3* | 4 | 4 |
| **Cost** | 1 | 2 | 3 | 5 |
| **Explainability** | 4 | 3* | 3 | 5 |
| **Time to deploy** | 1 | 2 | 4 | 5 |
| **Data privacy** | 4 | 2 | 2 | 5 |
| **Vendor lock-in** (5 = least) | 3 | 1 | 4 | 5 |
| **Total, of 30** | **17** | **13** | **20** | **29** |

*\* Placeholder. We have not tested a product, so 3 means "unknown", not "average".*

**Why these scores**

- **Accuracy:** the three tested options tied. None gets a 5, because all of them can miss a bill resent under a new number.
- **Cost:** the prompt is cheap to run, but integration and support are extra.
- **Explainability:** rules name the limit that was broken. The LLM gives a reason, but the reason can be wrong.
- **Time to deploy:** rules are live. A prompt is quick to pilot once privacy is approved. Build needs labeled history first, and buy needs a contract and integration.
- **Data privacy:** a prompt sends invoice data to the AI provider, and a cloud-hosted product sends it to the vendor.
- **Vendor lock-in:** a purchased tool holds our workflows and history. Build has no vendor, but depends on the few people who can maintain it.

**Does the result depend on how we weight the scores?** Not among the options we tested: rules only ties or wins on every line. If a product earned a 5 for both accuracy and explainability, accuracy would have to count more than 13 times as much as each other line for buying to win.

## Recommendation

**Keep the match rules, and fix two gaps that no AI option solves:**

1. **Invoices with no PO go to a person.** The rules used to let these through. In our test, this caught 49 more exceptions and added 201 needless reviews, across 5,000 invoices **[Practice data]**. *Owner: AP Manager, to approve.*
2. **Check every bill on the PO before releasing a quantity hold.** This is how a clerk spots a resent bill, such as the $11,779.20 one in our test **[Practice data]**. Longer term, ask suppliers for a packing slip number on each invoice. *Owner: AP Manager.*

**If we do nothing:** the rules keep running, but both gaps stay open.

## What would change my mind

| If we learn that | I would then consider |
|---|---|
| On one month of real invoices, the rules miss problems that a model catches, worth more than about $32,000 a year **[Estimate]**. That is the build cost spread over three years, plus running cost | **Build** |
| The facts we need, such as packing slip numbers, arrive only on scans or emails | **Prompt,** to read the document. The rules would still decide |
| AP also needs invoice capture, approvals and payments | **Buy,** after a trial on our own invoices |
| Real invoices are too messy for the rules, and clerks are swamped by false holds | **Clean the data first,** then retest all four |

**What would not change my mind:** a vendor quoting a high accuracy figure. Paying every invoice unchecked scored 81% on our 1,000 test invoices **[Practice data]**. Ask how many real problems the tool caught and how many good invoices it held.

## Challenge from Procurement, and our response

*This is a role-play: the Procurement Director's view was written to test the recommendation. No vendor was contacted.*

| The challenge | Our response | Verdict |
|---|---|---|
| **"You scored my option without testing it."** Buying came last, and two of its six scores are guesses | Fair. The 13 shows how little we know, not that products are poor. If we raise buying to 5 on accuracy and explainability, 4 on privacy, and 3 on cost, time and lock-in, it reaches 23. Rules only still has 29 | **Accepted in part.** The ranking holds, but the evidence on buying is thin |
| **"You compared a whole product with one feature."** A tool also captures invoices, routes approvals and pays. The matrix gives no credit for that | True. This memo covers only finding exceptions. A wider AP project could justify a product, but it needs its own business case and owner | **Accepted.** It is a different decision |
| **"Rules are not free."** Clerks spend about $79,000 a year reviewing exceptions **[Estimate]** | Right, and "no new software" does not mean no cost. But a tool that finds the same exceptions leaves the same reviews. It saves money only if it makes each review faster or prevents exceptions. That $79,000 is also staff time, not cash, unless it cuts overtime, temporary staff or hiring | **Accepted in part.** Vendors should show minutes saved per exception |
| **"Your test was built for the rules to win."** The data is synthetic and tidy | True, and our evidence memo says so. It is a reason to test on real invoices, not to sign a contract | **Accepted.** This is the strongest challenge |
| **"You are already locked in to Oracle."** One more vendor changes little | A second system adds a contract, an integration and another copy of our invoice data. Oracle's own tolerance holds should be checked first, because we may already pay for them | **Not accepted** |

**Does this change the recommendation?** No. We still would not buy now. It does change what we can claim: **we have no case for buying yet, which is not the same as showing that buying is worse.**

**What we would add:** give buying a fair test. Procurement asks two or three vendors the same written questions, with no commitment to buy:

1. How many real problems did your tool catch, and how many good invoices did it hold, at a customer like us?
2. What does it do when an invoice has no PO?
3. Can it spot a bill resent under a new number, for the same amount as an expected delivery?
4. How many minutes does it save on each exception?
5. What is the full three-year cost, including setup, integration and exit?
6. Where is our data stored, and how do we get it back?

A vendor with good answers can then be tried on the same month of real invoices as the rules, once the Data Protection Officer approves sharing the data. *Owner: Procurement Director.*

## Next step

Run the rules on one month of real invoices. That is the cheapest test of this recommendation, and it gives every other option a fair target to beat. *Owner: AP Manager, with the Oracle Lead supplying the data.*
