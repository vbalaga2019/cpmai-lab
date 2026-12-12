# LinkedIn post #1 (Proof #1): the better score was the worse model

Source: the Day 4 leakage demo in `LEARNINGS.md` (`notebooks/10_simple_model.py` on the `leakage-demo` branch). Synthetic data; the leak was caused on purpose. One lesson, 245 words. Every number was checked against `LEARNINGS.md` on Day 6.

---

**The better score was the worse model.**

I'm learning the PMI-CPMAI method in a self-directed lab: synthetic invoice data and the AP hold problem I know from ERP programs. Not a client project.

I trained a small model to spot problem invoices. It scored 99.7%.

Then I added one wrong column on purpose: the cause of the problem, which AP only knows after someone investigates. The score went from 99.7% to 100%.

On the day an invoice arrives, that column is blank. With it blank, the same model missed all 175 problem invoices. Its 82.5% is what you get by calling every invoice clean.

That's data leakage: the model learned from information it won't have when it has to predict. A careful test didn't catch it, because the column was in both the training and the test data. (The honest 99.7% wasn't a win either: simple matching rules did just as well.)

Why a PM should care: in a vendor demo, you see the score, not the columns. A near-perfect score means you check harder, not that you go live.

In every AI vendor demo, I'll now ask:
1. Which input matters most, and when is it filled in?
2. Blank it out and score again. What happens?
3. Was every input known on the day of the prediction, and can you prove it?

ERP people already know when each field gets filled in. That's the skill this needs.

Lab write-up: https://github.com/vbalaga2019/cpmai-lab

#CPMAI #ERP #AIProjectManagement

---

## Number check

| In the post | In LEARNINGS.md |
|---|---|
| 99.7% honest model | Honest tree on 1,000 later invoices: 99.7% |
| 99.7% to 100% | "the test score rose from 99.7% to 100%" |
| Missed all 175 | Leaked tree with the cause blank: 175 of 175 missed |
| 82.5% = calling every invoice clean | Doing nothing: 82.5% (825 of 1,000 clean) |
| Column in both training and test data | "The column was in both train and test, so the date split scored 100% too" |
| Rules did just as well | "The 99% model only tied with the three-way match. Both missed one exception" |
| The three demo questions | Day 4 vendor-demo checklist |
