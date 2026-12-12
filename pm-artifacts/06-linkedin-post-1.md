# LinkedIn post #1 (Proof #1): the better score was the worse model

Source: the Day 4 leakage demo in `LEARNINGS.md` (`notebooks/10_simple_model.py` on the `leakage-demo` branch). Synthetic data; the leak was caused on purpose. Every number was checked against `LEARNINGS.md` on Day 6.

---

**The better score was the worse model.**

I'm working through the PMI-CPMAI method in a self-directed lab, using synthetic invoice data and the AP hold problem I know from ERP programs.

I trained a small model to spot problem invoices. It scored 99.7%.

Then I added one wrong column on purpose: the cause of the problem. AP only knows the cause after someone investigates. The score went from 99.7% to 100%.

On the day an invoice arrives, that column is blank. With it blank, the same model missed all 175 problem invoices. Its 82.5% is what you get by calling every invoice clean.

That's data leakage: the model learned from information it won't have when it has to predict.

What I took from it:

1. Picking on accuracy alone, I would have chosen the model that catches nothing.
2. 0.3 points looks like normal progress. The warning was the perfect score and one column doing all the work.
3. ERP people already know how to catch this. A resolution code is filled in at the end of the process, not the start. Ask when each field gets filled in.

The honest 99.7% wasn't a win either. Simple matching rules did just as well, and a model that learns the rules back means paying to rebuild something you already have. So the lab's answer was: keep the rules.

A near-perfect score means you check harder, not that you go live.

The question I'll ask any AI vendor: "Was every input known on the day of the prediction, and can you prove it?"

Lab write-up: [link to the GitHub repo]

#CPMAI #ERP #AIProjectManagement

---

## Number check

| In the post | In LEARNINGS.md |
|---|---|
| 99.7% honest model | Honest tree on 1,000 later invoices: 99.7% |
| 99.7% to 100% | "the test score rose from 99.7% to 100%" |
| Missed all 175 | Leaked tree with the cause blank: 175 of 175 missed |
| 82.5% = calling every invoice clean | Doing nothing: 82.5% (825 of 1,000 clean) |
| 0.3 points | 100 minus 99.7 |
| Rules did just as well | "The 99% model only tied with the three-way match. Both missed one exception" |
