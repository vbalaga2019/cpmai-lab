# AP Exception Assistant: Risks and Controls

**Project:** AI assistant for working invoice exceptions (new Phase I)
**Status:** Draft for review by the AP Manager, Internal Audit and the Data Protection Officer
**Data:** No real data used. Ratings are **[Judgment]**.

## What the assistant may and may not do

| May | May not |
|---|---|
| Summarize the hold and every bill, delivery and payment on the PO | Release a hold |
| Draft emails to suppliers, buyers and Receiving | Send any email without a clerk's approval |
| Read replies and draft the next step | Change any Oracle record, including supplier bank details |
| Draft the release note | Recommend pay or hold (the clerk decides) |

## Risk register

| # | Risk | Likelihood | Impact | Controls | Owner |
|---|---|---|---|---|---|
| 1 | **Clerks approve drafts and summaries without reading them**, so the human check exists on paper only | High | High | The assistant never releases or sends. Every month, plant 10 drafts with a known error and measure how many clerks catch. Flag approvals faster than 10 seconds. A senior clerk reviews 20 approved cases a month | AP Manager |
| 2 | **A wrong amount, quantity or date** in a summary or email | Medium | High | Numbers come from Oracle fields, never written by the AI. An automatic check blocks any draft whose numbers do not match Oracle | Oracle functional lead |
| 3 | **A supplier reply asks to change bank details or pay elsewhere**, and the assistant drafts a step that helps | Low | Very high | The assistant flags any mention of bank details, remittance or a new account and routes it to the existing supplier change procedure. It never drafts a reply to it | AP Manager with Treasury |
| 4 | **Supplier and employee data sent to an AI provider** | High (it is how it works) | Medium | Data Protection Officer approval before the pilot. A contract that bars the provider from training on our data. Send only the fields each task needs; never bank details | Data Protection Officer |
| 5 | **Email goes to the wrong person** | Low | Medium | Addresses come only from the supplier master and the PO buyer, never from the AI | AP Manager |
| 6 | **The provider updates the model and behavior changes** | Medium | Medium | Retest on a fixed set of 50 cases before accepting any model change; hold the old version until it passes | IT application owner |
| 7 | **Time saved is not turned into value**, so the benefit never shows up | High | Medium | The sponsor names where the freed hours go before the pilot, and the KPI is measured | Sponsor |

## The control an auditor will test first

Risk 1. Approval by a person is what makes risks 2, 3 and 5 acceptable. If clerks stop reading, all four fail together. The planted-error test is the evidence that the control operates, not just that it exists.

**Proposed kill criterion:** if clerks catch fewer than 9 of 10 planted errors in two months running, stop the pilot **[Judgment]**.
