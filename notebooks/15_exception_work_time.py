"""
New Phase I, step 1: where does a clerk's time go when working an exception?

Question: of the about 15 minutes a clerk spends on each exception worked,
which steps take the time? This is the baseline any AI assistant must improve.

IMPORTANT: there is no real time study. The step times below are assumptions
[Judgment], so the result shows the shape of those assumptions. Replace them
with a timed sample of 30 real exceptions before using any figure.

Run:
    .venv/Scripts/python.exe notebooks/15_exception_work_time.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(42)  # same "random" numbers every run

# ---------- 1. Assumptions [Judgment], minutes of clerk time ----------
# Average minutes for each step, by hold reason. Waiting is not clerk time.
STEP_MINUTES = {
    #                          price  qty received  qty ordered
    "1 Open and read the hold":   (1.5, 1.5, 1.5),
    "2 Review bills and deliveries on the PO": (3.0, 4.5, 5.0),
    "3 Write to supplier, buyer or Receiving": (3.5, 2.5, 3.5),
    "4 Read replies and chase again": (2.0, 1.5, 2.0),  # per follow-up round
    "5 Decide": (1.0, 1.0, 1.5),
    "6 Release and document": (2.0, 2.0, 2.0),
}
REASONS = ["PRICE", "QTY RECEIVED", "QTY ORDERED"]

# Share of exceptions that need someone outside AP, by reason [Judgment].
# Price: the buyer corrects the PO or the supplier issues a credit.
# Qty received: often Receiving just posts the receipt, so less contact.
NEEDS_CONTACT = {"PRICE": 0.85, "QTY RECEIVED": 0.70, "QTY ORDERED": 0.90}

# Average follow-up rounds when someone is contacted [Judgment].
FOLLOW_UPS = {"PRICE": 1.6, "QTY RECEIVED": 1.3, "QTY ORDERED": 1.5}

# Yearly volume and pay, from the existing baseline (config/baseline_cost.toml)
EXCEPTIONS_WORKED_A_YEAR = 7043  # 60,000 invoices x 18.1% x 65% worked
HOURLY_COST = 45


def vary(mean, size):
    """Real step times vary: most are near the average, a few take much longer."""
    return rng.gamma(shape=4, scale=mean / 4, size=size)


# ---------- 2. One row per exception, one column per step ----------
holds = pd.read_csv(ROOT / "data" / "hold_history.csv")
rows = []
for reason, group in holds.groupby("hold_reason"):
    i = REASONS.index(reason)
    n = len(group)
    contacted = rng.random(n) < NEEDS_CONTACT[reason]
    rounds = np.where(contacted, rng.poisson(FOLLOW_UPS[reason], n), 0)
    steps = pd.DataFrame({"hold_id": group["hold_id"].values, "hold_reason": reason})
    for step, means in STEP_MINUTES.items():
        minutes = vary(means[i], n)
        if step.startswith("3"):
            minutes = np.where(contacted, minutes, 0)        # no contact, no email
        if step.startswith("4"):
            minutes = minutes * rounds                       # one block per round
        steps[step] = minutes.round(1)
    rows.append(steps)

work = pd.concat(rows, ignore_index=True)
step_cols = list(STEP_MINUTES)

# Tie to the agreed baseline of 15 minutes per exception worked
# (config/baseline_cost.toml). Scaling keeps each step's share unchanged.
BASELINE_MINUTES = 15
raw_average = work[step_cols].sum(axis=1).mean()
work[step_cols] = (work[step_cols] * BASELINE_MINUTES / raw_average).round(1)
work["total"] = work[step_cols].sum(axis=1)
work.to_csv(ROOT / "data" / "exception_work_steps.csv", index=False)

# ---------- 3. Report ----------
print("WHERE THE CLERK'S TIME GOES (synthetic data, assumed step times)\n")
print(f"Exceptions simulated: {len(work)}   average {work['total'].mean():.1f} minutes each\n")

avg = work[step_cols].mean()
yearly_hours = avg * EXCEPTIONS_WORKED_A_YEAR / 60
table = pd.DataFrame({
    "Minutes": avg.round(1),
    "Share": (avg / avg.sum() * 100).round(0).astype(int).astype(str) + "%",
    "Cost a year": (yearly_hours * HOURLY_COST).round(-2).map("${:,.0f}".format),
})
print(table.to_string())
comms = avg[step_cols[2]] + avg[step_cols[3]]
print(f"\nSteps 3 and 4 together (talking to people outside AP): "
      f"{comms:.1f} minutes, {comms / avg.sum():.0%}")

print("\nAverage minutes by hold reason")
by_reason = work.groupby("hold_reason")[step_cols + ["total"]].mean().round(1).T
print(by_reason.to_string())
