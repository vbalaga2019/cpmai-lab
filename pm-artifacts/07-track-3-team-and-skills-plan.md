# Team and Skills Plan: Finding Steady Supplier Overcharges (Track 3)

**Methodology:** CPMAI Phase I, Business Understanding
**Date:** 2026-12-17
**Status:** Draft for sponsor review
**Follows:** [Scope Statement](07-track-3-scope-statement.md) and [Solution Sketch](07-track-3-solution-sketch.md)

> **Practice case.** The company is fictional and the data is synthetic. In the lab, one person plays every role. This plan shows who a real project would need.

**Labels:** **[Estimate]** is an assumption, not measured. Confirm it with the named owner before using it in a budget. **[Judgment]** is a typical ERP pattern.

## Recommendation

**Staff the supplier report now, using people we already have. Do not hire or contract a data scientist or MLOps engineer** unless the model passes its Day 9 evaluation and has a business case. On current numbers it has none.

## Who is needed

| Role | What they do here | Report only | If a model goes ahead |
|---|---|---|---|
| **Sponsor** | Approves scope, funding and each go/no-go | Yes | Yes |
| **Project manager** | Plans the work, runs the gates, keeps the decision record | Yes | Yes |
| **AP lead (AP Manager)** | Owns the report and its cutoff, and assigns the reviewer | Yes | Yes |
| **AP analyst** | Checks each listed supplier against the contract and logs the outcome | Yes | Yes |
| **Procurement Manager** | Confirms contract prices and contacts the supplier | Yes | Yes |
| **Oracle Lead** | Approves read-only access, confirms the tables, and supplies the PO price at invoice date | Yes | Yes |
| **Data engineer** | Builds the weekly extract, completeness check and price history | Yes, or a skilled Oracle report developer | Yes |
| **Finance Controller** | Confirms the success criteria, the recovery rate and the savings | Yes | Yes |
| **Data scientist** | Builds the model and tests it against the report | **No** | Yes |
| **MLOps engineer** | Deploys the model, watches for declining results, and manages versions and rollback | **No** | Only after a go decision |
| **Data Protection Officer** | Reviews the extract and who can see the review log | Brief review | Brief review |

## Time needed for a real project

All figures are **[Estimate]**.

| Role | Setup | Ongoing |
|---|---|---|
| Project manager | 1 day a week for 6 weeks | None after handover |
| Data engineer or report developer | 10 to 15 days | 1 day a month |
| Oracle Lead | 3 to 5 days | A few hours a month |
| AP lead | 2 to 3 days | 1 hour a week |
| AP analyst | 1 day of training | About 2 hours a week |
| Procurement Manager | 1 day | As overcharges are confirmed |
| Finance Controller | 1 day | 1 hour a quarter |
| **Only for a model:** data scientist | 20 to 30 days | 2 days a month |
| **Only for a model:** MLOps engineer | 10 to 15 days | 2 days a month |

**Where the analyst's 2 hours come from:** our test listed 8 suppliers in 5,000 invoices (5 real, 3 honest). Scaled to 60,000 invoices, that is about 96 a year, or 2 a week, at 1 hour each (**agreed as the planning figure 2026-12-17**, still an estimate until real reviews are timed).

## Skills we need and how to get them

| Skill | Likely gap **[Judgment]** | How to close it |
|---|---|---|
| Oracle Payables and Purchasing data | Small: the Oracle team has it, but is often busy | Book the Oracle Lead's time before the project starts |
| Contract price checking | Medium: AP knows invoices, Procurement knows contracts | A one-page checklist, and Procurement joins the first 10 reviews |
| Reading the report | Small | One-hour session: a listing is a reason to look, not proof |
| Choosing the cutoff | Medium: it trades money lost against checking time | The project manager shows AP the cost of each option |
| Building and testing a model | Large | Contract it, and only after a go decision |
| Running a model in live use | Large | Agree who will support it **before** approving the build |

## Who decides what

| Decision | Decides | Consulted |
|---|---|---|
| Scope, funding, go/no-go | Sponsor | Everyone below |
| Report cutoff | AP Manager | Finance Controller, project manager |
| Is this a real overcharge? | AP analyst | Procurement Manager |
| Contact the supplier | Procurement Manager | AP Manager |
| Access to Oracle data | Oracle Lead | Data Protection Officer |
| Is the saving real? | Finance Controller | AP Manager |

The person who builds a model does not approve it for use.

## Main staffing risks

| Risk | Response |
|---|---|
| **The Oracle Lead is pulled onto other work,** such as a patch or month-end | Agree dates with their manager, and avoid month-end |
| **Reviews stop after the first month** because AP is busy, so nothing is saved | Track overdue reviews. The AP Manager can raise the cutoff to cut the workload |
| **AP and Procurement disagree on whose job it is** | Use the decision table above, and agree a handover time |
| **A model is built and nobody can support it** | No named support owner, no build |

## Decisions needed

1. **Sponsor:** agree that no data scientist or MLOps engineer is funded for now.
2. **AP Manager:** name the analyst and protect about 2 hours a week.
3. **Oracle Lead:** confirm 3 to 5 days, and who builds the extract.
