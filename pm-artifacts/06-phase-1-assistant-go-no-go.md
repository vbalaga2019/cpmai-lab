# Phase I Go/No-Go: AI Assistant for Working Invoice Exceptions

**Status:** Draft for sponsor decision
**Data:** Synthetic practice data. Step times and savings are **[Judgment]**; costs are **[Estimate]**.
**Evidence:** `notebooks/15_exception_work_time.py` to `18_assistant_business_case.py`; [Risks and Controls](06-ai-assistant-risks-and-controls.md)

## Decision requested

**No-go on the AI assistant. Go on the free tools and process fixes.** Spend about $6,300 once on a PO history screen, email templates and a release picklist, and confirm the receiving fix. Keep the $40,000 assistant build unspent.

## The question

Can an AI assistant cut the time a clerk spends working each exception (reading the PO, writing to suppliers, chasing replies, documenting the release) without weakening control over what gets paid?

## What we found

| Step | Clerk cost a year | Minutes per exception |
|---|---|---|
| Today | $79,400 | 15.0 |
| After the free tools and process fixes | About $40,000 | 10.8, on about 4,940 exceptions instead of 7,043 |
| AI assistant on top, after the clerk checks its work | Saves about $10,000 | Saves 2.7 net |

| Business case **[Estimate]** | Amount |
|---|---|
| One-time build | $40,000 |
| Running cost a year, including the control tests | $15,200 |
| Benefit a year, clerk time valued generously | $10,000 |
| **Net a year** | **About -$5,200: never pays back** |

The running cost alone is more than the benefit. Even a free build would lose money.

## Why the answer is no

1. **The free options take half the cost first.** About $6,300 of one-time work removes about $39,000 a year **[Estimate]**.
2. **Checking the AI's work costs time.** A quarter of the AI's gross saving goes on the clerk's review, and that review is the main control.
3. **The controls cost money every year.** Planted-error tests and senior reviews are $3,200 of the $15,200 running cost. Without them an auditor would not accept the assistant.
4. **The saving is a fraction of one clerk.** 222 hours a year is capacity, not cash, unless the sponsor names where the hours go.

## Reopen if any of these is true

| Condition | Why |
|---|---|
| Exceptions worked rise to about 14,000 a year, for example in a shared service center | At 2.7 minutes saved, that volume pays back the build in three years |
| A timed study of 30 real exceptions shows about 7.7 net minutes AI could save | The same payback at today's volume |
| An AP product offers the assistant built in for under about $6,800 a year | No build cost; the internal control tests (about $3,200) still apply |

## Do now, without AI

| Action | Owner | Due |
|---|---|---|
| Time 30 real exceptions against the six steps | AP Manager | Week 2 |
| Build the PO history screen | Oracle functional lead | Week 6 |
| Email templates and release picklist | AP Manager | Week 4 |
| Dock check, then same-day receipt posting if late posting is confirmed | Receiving Manager | Weeks 2 to 4 |

## Sponsor decision

- [ ] **No-go on the assistant; fund the free tools and fixes (recommended)**
- [ ] Conditional go: fund the time study and Phase II only
- [ ] Go

| Role | Name | Decision | Date |
|---|---|---|---|
| Sponsor | | | |
| AP Manager | | | |
