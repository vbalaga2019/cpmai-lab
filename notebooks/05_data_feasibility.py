"""
Step 5 (Phase II): data feasibility check for invoice exception triage (synthetic data).

Question: can the hold history in Oracle support the prediction
"Will this hold clear within 3 days without anyone chasing it?"

We score six areas: exists, enough, quality, available in time, access, labeling cost.
The answer key stands in for asking the AP clerks what really happened.
Run after 02_generate_holds.py:
    python notebooks/05_data_feasibility.py
"""
import sys
from pathlib import Path

import pandas as pd

# Optional: pass another data folder to test the checker, e.g. a copy with problems added
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data"

# ---------- Assumptions you can change (choices, not facts) ----------
DAYS_LIMIT = 3              # "cleared quickly" means released within this many days
MINUTES_TO_LABEL = 5        # clerk time to confirm one old hold by hand
HOURLY_RATE = 45            # same rate as the baseline cost
MIN_EXAMPLES = 100          # rough floor of examples per outcome, per hold reason

holds = pd.read_csv(DATA / "hold_history.csv", parse_dates=["hold_date", "release_date"])

# ---------- 0. Is the data clean enough to measure? Stop if not ----------
# Rules catch broken data; they cannot tell whether a "Yes" or "No" is true (accuracy)
ALLOWED_REASONS = {"PRICE", "QTY ORDERED", "QTY RECEIVED"}
ALLOWED_ACTIONS = {"Yes", "No"}
problems = {
    "hold reason not on the allowed list": ~holds["hold_reason"].isin(ALLOWED_REASONS),
    "action recorded not Yes or No": ~holds["action_recorded"].isin(ALLOWED_ACTIONS),
    "blank field": holds.isna().any(axis=1),
    "released before it was held": holds["release_date"] < holds["hold_date"],
    "same hold ID more than once": holds["hold_id"].duplicated(keep=False),
}
found = {rule: int(bad.sum()) for rule, bad in problems.items() if bad.any()}
if found:
    print("STOP: fix the data before measuring feasibility")
    for rule, count in found.items():
        print(f"   {rule}: {count} rows")
    sys.exit(1)
print("0. CLEAN: all data rules passed\n")

truth = pd.read_csv(DATA / "hold_answer_key.csv")
holds = holds.merge(truth, on="hold_id")
days = (holds["release_date"] - holds["hold_date"]).dt.days

# ---------- 1. Does the outcome exist in Oracle? ----------
# There is no "was chased" field, so build the best stand-in label from what Oracle has
holds["proxy_label"] = (holds["action_recorded"] == "No") & (days <= DAYS_LIMIT)
print("1. EXISTS")
print("   Oracle has no 'was chased' field. Stand-in label: no action recorded AND "
      f"released within {DAYS_LIMIT} days.\n")

# ---------- 2. Is there enough of it? ----------
print("2. ENOUGH")
print(f"   Holds: {len(holds)}, from {holds['hold_date'].min():%b %Y} to {holds['hold_date'].max():%b %Y}")
by_reason = holds.groupby("hold_reason")["cleared_without_help_3d"].agg(
    holds="count", cleared_alone="sum")
by_reason["needed_help"] = by_reason["holds"] - by_reason["cleared_alone"]
by_reason["enough?"] = (by_reason[["cleared_alone", "needed_help"]].min(axis=1) >= MIN_EXAMPLES).map(
    {True: "yes", False: "THIN"})
print(by_reason.to_string().replace("\n", "\n   "), "\n")

# ---------- 3. Is the outcome label good enough? ----------
p, t = holds["proxy_label"], holds["cleared_without_help_3d"]
agree = (p == t).mean()
precision = (p & t).sum() / p.sum()          # of holds the stand-in calls "cleared alone", truly did
recall = (p & t).sum() / t.sum()             # of holds that truly cleared alone, stand-in finds
other = (holds["release_reason"] == "Other").mean()
print("3. QUALITY")
print(f"   Stand-in label agrees with the truth on {agree:.0%} of holds")
print(f"   Of holds it calls 'cleared alone', truly cleared alone: {precision:.0%} "
      f"(the rest were chased by phone or email, with nothing logged)")
print(f"   Of holds that truly cleared alone, it finds: {recall:.0%}")
print(f"   Release reason 'Other': {other:.0%} of holds\n")
print("   Truth (rows) against stand-in label (columns):")
table = pd.crosstab(t.map({True: "truly alone", False: "truly chased"}),
                    p.map({True: "label: alone", False: "label: chased"}))
print("   " + table.to_string().replace("\n", "\n   "), "\n")

# ---------- 4. Is each field known when the hold is placed? ----------
known_at_hold = ["hold_reason", "hold_date", "billed_to_date", "received_to_date"]
known_after = ["release_date", "release_reason", "action_recorded"]
print("4. AVAILABLE IN TIME")
print(f"   Usable as inputs (known when the hold is placed): {', '.join(known_at_hold)}")
print(f"   Leakage risk (known only after release): {', '.join(known_after)}\n")

# ---------- 5. Access (not measurable from the data) ----------
print("5. ACCESS")
print("   Not in the data: confirm a repeatable Oracle extract and who owns the hold data.\n")

# ---------- 6. Cost to fix the labels by hand ----------
to_check = int(p.sum())                      # confirm every stand-in "cleared alone" with the clerk
cost = to_check * MINUTES_TO_LABEL / 60 * HOURLY_RATE
print("6. LABELING COST")
print(f"   Holds to confirm by hand: {to_check} at {MINUTES_TO_LABEL} min and ${HOURLY_RATE}/hour "
      f"= about ${cost:,.0f} (estimate)")
print("   Catch: clerks must remember calls they never logged, so a better fix is to start")
print("   logging every chase now and build the labels going forward.")
