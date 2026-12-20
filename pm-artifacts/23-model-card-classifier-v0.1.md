# Model Card: Invoice Exception Classifier v0.1 (Track 1)

**Methodology:** CPMAI Phase V, Model Evaluation
**Date:** 2026-12-20
**Status:** **Not approved for any live use.** No-go by the sponsor on 2026-12-17 (practice role). This card approves nothing
**Owner:** model owner (role). No real person is named
**Decision record:** [Phase V gate](08-phase-5-evaluation-gate.md)

> **Practice case.** The company is fictional and the data is synthetic. **[Practice data]** is counted from synthetic invoices. **[Estimate]** is an assumption to confirm.

**In one sentence:** this small decision tree flags invoices that look wrong, and on our test data it only repeats what the free match rules already do.

## Intended use and limits on use

| Use | Status |
|---|---|
| Practicing evaluation, monitoring and drift testing in this lab | **Allowed** |
| Suggesting to a clerk which invoices to check | **Designed for this, not approved** |
| Holding, releasing or paying an invoice without a person | **Prohibited** |
| Scoring clerks, or rating suppliers | **Prohibited.** Scoring clerks with AI would probably be high risk under the EU AI Act ([checklist](20-compliance-checklist-track-3.md)) |
| Replacing the Oracle match rules | **Prohibited.** The rules are the fallback |

## What it is

| Item | Detail |
|---|---|
| **Type** | Decision tree, at most three yes/no questions deep |
| **File** | [classifier_v0.1.joblib](../models/classifier_v0.1.joblib), with its fingerprint in the [sealed test manifest](../data/sealed/manifest.json) |
| **Learned from** | 5,000 synthetic invoices in `data/prepared/`, built by [12_classifier.py](../notebooks/12_classifier.py) |
| **Seven facts it is given** | Price gap in percent and in dollars, quantity gap, days from PO to invoice, days from receipt to invoice, invoice amount, possible duplicate |
| **Left out on purpose** | Supplier size, past exception rate and past invoice count, to avoid bias and leakage |
| **Flags when** | The score is 0.10 or more |

**Do not confuse it** with the two earlier models in `notebooks/models/`, which also carry "v01" in their names. They are not this model.

## Results [Practice data]

| Test | Invoices | Problems missed | Good invoices wrongly held | Against the match rules |
|---|---|---|---|---|
| Second batch | 5,000 | 1 of 900 | 1 of 4,100 | Same answer on every invoice |
| **Sealed test, opened once** | 5,000 | 0 of 900 | 1 of 4,100 | Same totals |
| Next quarter, freight inside the price | 2,000 | 1 of 500 | **221 of 1,500 (14.7%)** | Rules: 273 wrongly held |

**The money:** about $15,000 a year worse than the rules **[Estimate]**, because it costs money to run and finds nothing extra.

## Known limits

- **It has never seen a real invoice.**
- **It is a copy of the rules.** It learned a price limit of about 2.3% from examples, while the AP policy is 2%.
- **It ignores duplicates.** It is given the duplicate warning but never learned to use it. It missed a $29,176 duplicate that the rules caught.
- **It cannot judge an invoice with no PO.** It let these through in the messy-invoice test.
- **It cannot tell freight from a price increase** when freight is inside the unit price.
- **Its scores are almost always near-certain,** so a high score is not useful evidence on its own.

## Fairness by supplier size

Small suppliers' good invoices were not wrongly held more often. On the harder batch the rates were 0.35% for small, 0.69% for medium and 1.07% for large suppliers **[Practice data]**. The counts are too small to prove it fair, and synthetic data says nothing about real suppliers.

## How to switch it off

It is not running anywhere. If it ever is, use Card D of the [incident runbook](16-incident-runbook.md) to switch to the match rules, after checking that the rules are healthy.

## What would reopen it

All three conditions in the [Phase V gate](08-phase-5-evaluation-gate.md#what-would-reopen-this-decision). Any retrained version needs a new version number, a new card and a newly sealed test.

**Evidence:** [12_classifier.py](../notebooks/12_classifier.py) | [opened.json](../data/sealed/opened.json) | [09_drift.py](../notebooks/09_drift.py) | [26_vendor_fairness.py](../notebooks/26_vendor_fairness.py) | [LEARNINGS.md](../LEARNINGS.md), Days 5 to 9
