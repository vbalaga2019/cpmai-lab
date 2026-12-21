# STAR Interview Story

**Status:** Script ready to practice. Not yet timed aloud. Self-directed lab on synthetic data; costs are estimates.

**If you only remember one line:** "I built the model, tested it against the free option, and recommended not buying it."

## The story

**Situation**

> In ERP programs, I've seen AP teams work invoice exceptions by hand. To learn how to judge AI for that problem, I ran a self-directed lab on synthetic data. In my model company, about 18% of invoices went on hold, costing roughly $79,000 a year in review time.

**Task**

> I took the project lead's role: use PMI's CPMAI method to decide whether AI was worth funding, not just whether it could be built.

**Action**

> I took three ideas through phase gates. First I set the bar: what do the free match rules already catch? It was 899 of 900 exceptions. Then I checked the data, built a small practice model with an AI coding assistant, and fixed the pass criteria before opening a sealed test. I also designed the controls: human review, monitoring, and an agent designed to wait for approval before releasing a supplier email.

**Result**

> On 5,000 sealed invoices, the model and the free rules made identical calls. It would have cost an estimated $50,000 to build and $15,000 a year to run, for no extra benefit. So I recommended no-go. I also learned to test the human check: I got only 8 of 20 invoices right myself. Next, I'd test the rules on one month of real invoices.

## Likely follow-ups

| Question | Answer |
|---|---|
| If the rules caught 899 of 900, why build a model at all? | The rules set the bar, but a high score alone doesn't tell you whether a model could add anything. So I built a small practice version and compared the two on a sealed test before recommending any real money. They made identical calls, so the $50,000 build stayed unfunded. |
| What did you prove on synthetic data? | That the rules were enough on this data. Real invoices are messier, so the next step is testing the rules on one month of them. |
| So you saved $50,000? | No. It's an estimated cost avoided, in a lab. |
| Was this a real client? | No. The data was synthetic, and I played every role. |
| What happened to the other two ideas? | The AI assistant never paid back on paper, so it stopped before any build. The supplier overcharge report found 19 of 20 overchargers, but 11 of the 30 suppliers it listed were honest. It was not approved for weekly use. |
| Was it ready to go live? | No. None of the 25 go-live items was closed, and eight risks were at or above the limit. |
| Could the agent send an email without approval? | My risk review found three ways around the approval step. The fixes are designed but not built, so it isn't ready for real suppliers. |
| Isn't a no-go a failure? | No. The gates did their job: they stopped spending before the build was funded. |
| What went wrong? | My sizing. I guessed $40,000 at risk in the review queue, and it was about $1 million. Now I ask for a data sample first. |

## Delivery notes

- **Give the synthetic-data caveat once**, in the Situation. It covers every number after it.
- **Say "lab" or "evaluation", not "pilot".** Nothing ran live.
- **Say "would cost", not "cost" or "saved".** The $50,000 build was never funded.

## Sources

| Figure | Source |
|---|---|
| 18% on hold, about $79,000 a year | [Baseline](02-baseline.md) |
| 899 of 900, $50,000, $15,000 a year | [Sponsor deck](25-sponsor-deck.pdf) |
| 8 of 20 right | [Clerk review app](12-clerk-review-app.md) |
| Agent approval gaps | [Agent rules](18-agent-rules.md) |
| $40,000 guess against $1,009,863 | [Retrospective](12-retro-and-iteration-2.md) |
| Sealed tests, other two ideas, go-live items and risks | [README](../README.md) |
