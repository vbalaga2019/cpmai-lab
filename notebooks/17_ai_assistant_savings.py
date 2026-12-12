"""
New Phase I, step 3: what does an AI assistant add, beyond the free options?

Question: of the 10.8 minutes per exception left after the PO history screen,
email templates and release picklist, how many does an AI assistant save,
once the clerk's time to check its work is counted?

The assistant drafts and summarizes; a clerk approves every email sent and
every hold released. All savings are assumptions [Judgment].

Run:
    .venv/Scripts/python.exe notebooks/17_ai_assistant_savings.py
"""
import pandas as pd

HOURLY_COST = 45
EXCEPTIONS_LEFT_A_YEAR = 4937   # after the process fixes, at most (step 2)
CLERK_HOURS_A_YEAR = 1700       # productive hours in one full-time year [Estimate]

# ---------- 1. Minutes left per step after the free tools (from step 2) ----------
MINUTES_LEFT = {
    "1 Open and read the hold": 1.8,
    "2 Review bills and deliveries on the PO": 2.1,
    "3 Write to supplier, buyer or Receiving": 1.7,
    "4 Read replies and chase again": 2.5,
    "5 Decide": 1.2,
    "6 Release and document": 1.4,
}

# ---------- 2. What the assistant does, and the share of each step it saves [Judgment] ----------
AI = {
    "1 Open and read the hold": (0.30, "One-paragraph summary of the hold"),
    "2 Review bills and deliveries on the PO": (0.40, "Lines up bills against deliveries and flags an extra bill"),
    "3 Write to supplier, buyer or Receiving": (0.50, "Drafts the email for this case, not a template"),
    "4 Read replies and chase again": (0.50, "Reads the reply and drafts the next step"),
    "5 Decide": (0.00, "Control choice: the clerk decides, so no saving is claimed"),
    "6 Release and document": (0.30, "Drafts the release note"),
}

# The clerk must read and check what the assistant produced [Judgment].
CHECK_MINUTES = 1.0

# ---------- 3. Minutes saved ----------
rows = []
for step, minutes in MINUTES_LEFT.items():
    share, what = AI[step]
    rows.append({"Step": step, "Minutes left": minutes,
                 "AI saves": round(minutes * share, 1), "What the assistant does": what})
table = pd.DataFrame(rows).set_index("Step")

gross = table["AI saves"].sum()
net = gross - CHECK_MINUTES
hours = net * EXCEPTIONS_LEFT_A_YEAR / 60

print("WHAT AN AI ASSISTANT ADDS AFTER THE FREE OPTIONS (assumed savings)\n")
print(table.to_string())
print(f"\nMinutes saved before checking:   {gross:.1f}")
print(f"Clerk's time to check the AI:   -{CHECK_MINUTES:.1f}")
print(f"Net minutes saved per exception: {net:.1f} of {sum(MINUTES_LEFT.values()):.1f}")
print(f"\nExceptions a year:  {EXCEPTIONS_LEFT_A_YEAR:,}")
print(f"Clerk hours saved:  {hours:,.0f} a year, about {hours / CLERK_HOURS_A_YEAR:.2f} of a full-time clerk")
print(f"Value of that time: ${hours * HOURLY_COST:,.0f} a year, before any AI costs")
