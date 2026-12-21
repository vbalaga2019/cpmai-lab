# LinkedIn post #2: the case study

**Status:** Draft, not posted. Attach the narrated demo video, 2 minutes 44 seconds (`cpmai-lab-demo-narrated.mp4`, kept outside the repo); the text refers to it. Synthetic data.

---

**I built an AI model that caught 899 of 900 problem invoices. Then I recommended not funding it.**

This is a self-directed lab using the PMI-CPMAI method. The data is synthetic, the costs are estimates, and it's not a client project. The problem is one I know from ERP programs: invoices that fail the match between PO, receipt and bill.

**The problem:** about 18% of invoices went on hold, costing roughly $79,000 a year in review time.

**The test:** I compared the model with the match rules a company already owns. On 5,000 sealed invoices, both made exactly the same calls.

**The decision:** no-go. The model would cost $50,000 to build and $15,000 a year to run, and would save nothing extra.

Two more ideas went through the same gates:
• An AI assistant for clerks never paid back. Stopped on paper.
• A supplier overcharge report, with no AI, found 19 of 20 overchargers. But 11 of the 30 suppliers it listed were honest. Not approved for weekly use.

The demo video (under 3 minutes) shows the clerk review screen and a follow-up agent that drafts supplier emails but waits for approval. The narration is a computer-generated voice.

My most humbling result: I tested the screen myself and got 8 of 20 invoices right. Putting a human in the loop isn't a control until you've tested the human.

What I'd ask a sponsor for next isn't a better model. It's one month of real invoices.

Before your next AI pitch, ask: what does the free option already catch?

Code and project documents: https://github.com/vbalaga2019/cpmai-lab

#CPMAI #ERP #AIProjectManagement

---

## Number check

| In the post | Source |
|---|---|
| 899 of 900, $50,000, $15,000 a year | [Sponsor deck](25-sponsor-deck.pdf), slide 5 |
| 18% on hold, about $79,000 a year | [Baseline](02-baseline.md) |
| Same calls on 5,000 sealed invoices | `data/sealed/opened.json` |
| Assistant never pays back | [Phase I go/no-go](06-phase-1-assistant-go-no-go.md) |
| 19 of 20 found, 11 of 30 honest | `data/day8_sealed/opened.json` |
| 8 of 20 right | [Clerk review app](12-clerk-review-app.md) |
