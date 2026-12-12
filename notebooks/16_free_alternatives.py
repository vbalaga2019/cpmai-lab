"""
New Phase I, step 2: what do the free, non-AI options save?

Question: before AI gets credit for any minute, how much of the clerk's time
do cheap tools and the planned process fixes remove? What is left is the
most an AI assistant could go after.

Uses data/exception_work_steps.csv from notebooks/15_exception_work_time.py.
All savings and costs are assumptions [Judgment] or [Estimate].

Run:
    .venv/Scripts/python.exe notebooks/16_free_alternatives.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
work = pd.read_csv(ROOT / "data" / "exception_work_steps.csv")

EXCEPTIONS_WORKED_A_YEAR = 7043  # from the baseline
HOURLY_COST = 45

# ---------- 1. Free tools: share of a step's time each one removes [Judgment] ----------
TOOLS = {
    "PO history screen": {
        "step": "2 Review bills and deliveries on the PO",
        "saves": 0.50,       # no more jumping between invoice, receipt and PO screens
        "one_time_cost": 4000,   # about 5 days of an Oracle analyst [Estimate]
    },
    "Email templates": {
        "step": "3 Write to supplier, buyer or Receiving",
        "saves": 0.40,       # the clerk still checks and adjusts each email
        "one_time_cost": 1500,   # about 2 days of AP Manager and IT time [Estimate]
    },
    "Release picklist": {
        "step": "6 Release and document",
        "saves": 0.40,       # pick a reason instead of typing a note
        "one_time_cost": 800,    # about 1 day of Oracle setup [Estimate]
    },
}

# ---------- 2. Process fixes: share of exceptions they remove [Practice data] ----------
# From the earlier Phase II work on 903 holds:
#   same-day receipt posting removes at most 201 holds
#   passing price differences up to $50 removes 69 holds
# "At most" is the ceiling; the dock check may show far fewer.
FIXES = {"Same-day receipt posting": 201, "Pass price differences up to $50": 69}
TOTAL_HOLDS = 903


def cost_a_year(minutes_per_exception, exceptions):
    return minutes_per_exception * exceptions / 60 * HOURLY_COST


# ---------- 3. Minutes saved per exception by the free tools ----------
before = work.drop(columns=["hold_id", "hold_reason", "total"]).mean()
after = before.copy()
rows = []
for tool, t in TOOLS.items():
    saved = before[t["step"]] * t["saves"]
    after[t["step"]] -= saved
    rows.append({
        "Option": tool,
        "Minutes saved per exception": round(saved, 1),
        "Saved a year": cost_a_year(saved, EXCEPTIONS_WORKED_A_YEAR),
        "One-time cost": t["one_time_cost"],
    })

# ---------- 4. Process fixes: fewer exceptions to work ----------
# Measured on the time left after the tools, so savings are not counted twice.
remaining_exceptions = EXCEPTIONS_WORKED_A_YEAR
for fix, holds_removed in FIXES.items():
    removed = EXCEPTIONS_WORKED_A_YEAR * holds_removed / TOTAL_HOLDS
    remaining_exceptions -= removed
    rows.append({
        "Option": fix + " (at most)",
        "Minutes saved per exception": 0,
        "Saved a year": cost_a_year(after.sum(), removed),
        "One-time cost": 0,
    })

table = pd.DataFrame(rows).set_index("Option")

# ---------- 5. Report ----------
print("WHAT THE FREE OPTIONS SAVE (synthetic data, assumed savings)\n")
shown = table.copy()
shown["Saved a year"] = shown["Saved a year"].round(-2).map("${:,.0f}".format)
shown["One-time cost"] = shown["One-time cost"].map("${:,.0f}".format)
print(shown.to_string())

today = cost_a_year(before.sum(), EXCEPTIONS_WORKED_A_YEAR)
left = cost_a_year(after.sum(), remaining_exceptions)
print(f"\nMinutes per exception: {before.sum():.1f} today, {after.sum():.1f} with the free tools")
print(f"Exceptions worked a year: {EXCEPTIONS_WORKED_A_YEAR:,} today, "
      f"{remaining_exceptions:,.0f} after the process fixes (at most)")
print(f"Clerk cost a year: ${today:,.0f} today, ${left:,.0f} left for AI to go after")

print("\nMinutes per step left after the free tools")
print(pd.DataFrame({"Today": before.round(1), "After free tools": after.round(1)}).to_string())
