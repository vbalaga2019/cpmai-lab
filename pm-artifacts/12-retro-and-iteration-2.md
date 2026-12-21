# Retrospective and Iteration 2 Plan

**For:** the sponsor, and whoever picks up the next iteration
**Methodology:** CPMAI, close of iteration 1 and return to Phases I and II
**Date:** 2026-12-20, covering December 7 to 20
**Status:** **Draft.** Written from the project records for the program manager to confirm. Iteration 2 is a proposal, not approved
**Related:** [Sponsor deck](25-sponsor-deck.pdf) | [Go-live checklist](17-go-live-checklist.md) | [Decision index](21-decision-and-sign-off-index.md) | [LEARNINGS](../LEARNINGS.md)

> **Practice case.** The company is fictional, the data is synthetic and every cost is an estimate. One person played every role.

**In one sentence:** we learned to say no with evidence, but all of it comes from made-up invoices, so iteration 2 should measure real ones before anyone builds more.

## What went well

| What | Evidence | Keep doing |
|---|---|---|
| **We stopped work that would not pay** | The $50,000 model build was never funded, and the AI assistant stopped at Phase I | Compare every AI idea with the free option first |
| **Final tests were sealed** | Rules committed before each opening, and each batch opened once | Fix the pass mark before seeing results |
| **We tested our own conclusions** | The leakage demo scored 100% and missed all 175 problem invoices. The stress test showed our data favored the rules | Treat a perfect score as a warning |
| **The results can be rebuilt** | `run_all.py` passed all 48 steps in a clean copy, and git found no difference in the rebuilt files | Run it before every release |
| **Predictions were written down** | 70 of 149 fully right (47%), with every gap recorded | Predict before looking |

## What didn't

| What | What happened | Lesson |
|---|---|---|
| **Sizing was poor** | I guessed $40,000 at risk on the clerk queue. It was $1,009,863 | Take a data sample before giving a number |
| **I was too hopeful about targets** | On Day 8 I expected three passes and got three misses. The supplier report let 32% of overpayments through before listing, against a 24% target | Write down what failure looks like first |
| **The human check did not work** | One untrained reviewer got 8 of 20 invoices right. Following every flag would have scored 11 | Test the reviewer, not only the model |
| **Approvals are weak evidence** | At the last count, 10 of 33 decisions had no recorded decider, and one person was both sponsor and project lead | Record who decided, and on which data, the same day |
| **Release checks came too late** | A personal email sat in the git history until the last day. Fixing it changed every commit ID | Check privacy and rebuild from day 1 |
| **Nothing met reality** | 0 of 25 go-live items are closed, and no real invoice was tested | More synthetic data will not fix this |

## The next three improvements

### 1. Test the match rules on one month of real invoices

**Question:** do the rules miss enough real money to justify anything more?

- **Do:** run today's rules at price limits of 2%, 1.5% and 1.0%, and have two people label a sample.
- **Also measure:** time 30 real exceptions to check the $79,000 a year. Compare dock and posting dates on 30 late receipts.
- **Report two numbers:** hours wasted on good invoices, and dollars paid on bad ones.
- **Cost:** up to 120 hours ($5,400), plus IT time that nobody has estimated.

| Result | Decision |
|---|---|
| A tighter limit saves under $5,400 a year | Leave the rules alone |
| Reviewers still disagree after one retry (kappa below 0.6), or more than a quarter are "can't tell" | Stop. The labels cannot support a decision |
| Rules miss $15,000 a year or less | Drop the model for good |
| A model could catch about $32,000 a year or more | Reopen the model case at Phase I. Three-year payback is assumed, for the CFO to confirm |
| Anything between $15,000 and $32,000 | No build. It would not repay $50,000 in three years |

### 2. Prove that the human check works

**Question:** does a trained clerk catch wrong flags and wrong drafts?

- **Do:** agree a pass mark first, train a clerk, then use a **new** set of invoices. The old 20 are known.
- **Include** wrong flags and wrong drafts on purpose, and require a reason for each decision.
- **Measure:** right decisions, wrong releases and time per invoice. Report team results only, under the approved clerk rule.
- **Decision:** if the clerk does no better than following every flag, human review cannot be listed as a control.

### 3. Make decisions traceable to named people

**Question:** could an auditor see who approved what, on which data?

- **Do:** name an owner for each role, with a separate sponsor, Controller and project lead.
- **Do:** have the sponsor confirm or reject the decisions with no decider, dated the day they answer. Never backdate.
- **Do:** ask someone independent to repeat one sealed test and the NIST self-assessment.
- **Measure:** every new decision records who, when, which data and what evidence.

## Order and owners

| Step | Needed first | Owner [Proposed] |
|---|---|---|
| 1. Name the owners | Sponsor's agreement to iteration 2 | Sponsor |
| 2. Settle which laws apply, and privacy approval | Named owners | Legal counsel |
| 3. Agree what one row is, and get the PO price as it was on the invoice date | Privacy approval | Data owner |
| 4. Run the real-invoice test, avoiding year-end close | Extract totals that match Oracle | Project manager |
| 5. Test the trained clerk | Pass mark agreed. Can use synthetic invoices, so it need not wait for steps 2 to 4 | AP process owner |

## Left out on purpose

Retraining, more agent features and more synthetic data. None of them shows how often these problems happen in real life.

**What this lab can still do alone:** write the test plan, the data request and the scoring script. The rest needs a real company, a data owner and approval.

## Decision requested

**Sponsor:** approve improvement 1, capped at 120 hours, once IT has estimated its time and the owners are named. Improvement 3 starts with it. Improvement 2 can wait if clerk time is short, because nothing is live.
