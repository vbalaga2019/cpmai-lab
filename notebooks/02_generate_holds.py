"""
Step 2: Add a synthetic hold history to the practice P2P data.

All data is made up. Run 01_generate_data.py first, then:
    python notebooks/02_generate_holds.py
Output goes to data/: hold_history, late_receipts, hold_answer_key

"Without help" means nobody in AP had to chase the hold.
"""
from pathlib import Path

import numpy as np
import pandas as pd

# ---------- Assumptions you can change (these are choices, not facts) ----------
SEED = 42
SELF_CLEAR_SMALL_SHORT = 0.80   # quantity short by under 25%: receipt usually follows
SELF_CLEAR_BIG_SHORT = 0.50     # quantity short by 25% or more
SELF_CLEAR_PRICE = 0.10         # buyer corrects the PO price without being asked
SELF_CLEAR_DUPLICATE = 0.00     # someone always has to cancel a duplicate
CHASE_NOT_RECORDED = 0.70       # chased by phone or email, with nothing logged
REASON_OTHER = 0.40             # release reason entered as "Other"

DATA = Path(__file__).resolve().parent.parent / "data"
rng = np.random.default_rng(SEED)

# ---------- 1. Every exception goes on hold on its invoice date ----------
holds = (pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"])
         .merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
         .merge(pd.read_csv(DATA / "goods_receipts.csv"), on="po_number"))
holds = holds[holds["true_cause"] != "clean"].reset_index(drop=True)
n = len(holds)
cause = holds["true_cause"]
holds["hold_id"] = [f"H{i:04d}" for i in range(1, n + 1)]
holds["hold_date"] = holds["invoice_date"]
# A duplicate bills more than was ordered in total, so it gets its own hold reason
holds["hold_reason"] = cause.map({"price_variance": "PRICE",
                                  "quantity_short": "QTY RECEIVED",
                                  "duplicate": "QTY ORDERED"})

# ---------- 2. The truth: did it clear by itself, or did someone chase it? ----------
missing_quantity = holds["invoice_quantity"] - holds["received_quantity"]
small_short = missing_quantity / holds["invoice_quantity"] < 0.25
chance = np.select(
    [(cause == "quantity_short") & small_short, cause == "quantity_short", cause == "price_variance"],
    [SELF_CLEAR_SMALL_SHORT, SELF_CLEAR_BIG_SHORT, SELF_CLEAR_PRICE],
    default=SELF_CLEAR_DUPLICATE)
holds["was_chased"] = rng.random(n) >= chance

# ---------- 3. How it was resolved ----------
# Normal fix: late receipt or PO price update. Some chased holds end in a supplier credit.
normal_fix = cause.map({"price_variance": "PO price updated",
                        "quantity_short": "Receipt posted",
                        "duplicate": "Invoice cancelled"})
credit_chance = cause.map({"price_variance": 0.4, "quantity_short": 0.3, "duplicate": 0.0})
got_credit = holds["was_chased"] & (rng.random(n) < credit_chance)
true_fix = normal_fix.mask(got_credit, "Supplier credit")

# ---------- 4. What Oracle recorded ----------
# Credits and cancellations always leave a record; other chasing often does not
can_go_unrecorded = true_fix.isin(["Receipt posted", "PO price updated"])
unrecorded = holds["was_chased"] & can_go_unrecorded & (rng.random(n) < CHASE_NOT_RECORDED)
holds["action_recorded"] = np.where(holds["was_chased"] & ~unrecorded, "Yes", "No")
holds["release_reason"] = true_fix.mask(rng.random(n) < REASON_OTHER, "Other")

# ---------- 5. How long it took (calendar days) ----------
self_days = np.where(rng.random(n) < 0.75, rng.integers(1, 4, n), rng.integers(4, 11, n))
quick_call_days = rng.integers(1, 8, n)     # unrecorded chasing tends to be quick
recorded_days = rng.integers(3, 21, n)
holds["days_on_hold"] = np.select([~holds["was_chased"], unrecorded],
                                  [self_days, quick_call_days], default=recorded_days)
holds["release_date"] = holds["hold_date"] + pd.to_timedelta(holds["days_on_hold"], unit="D")
holds["cleared_without_help_3d"] = ~holds["was_chased"] & (holds["days_on_hold"] <= 3)

# ---------- 6. Save (the truth goes ONLY in the answer key) ----------
late = holds[true_fix == "Receipt posted"]
late_receipts = pd.DataFrame({
    "receipt_number": [f"GR{i}" for i in range(600001, 600001 + len(late))],
    "po_number": late["po_number"],
    "receipt_date": late["release_date"],
    "received_quantity": missing_quantity[late.index],
})
late_receipts.to_csv(DATA / "late_receipts.csv", index=False)
holds[["hold_id", "invoice_id", "hold_reason", "hold_date", "release_date",
       "release_reason", "action_recorded"]].to_csv(DATA / "hold_history.csv", index=False)
holds[["hold_id", "was_chased", "cleared_without_help_3d"]
      ].to_csv(DATA / "hold_answer_key.csv", index=False)

# ---------- 7. Results and the Phase I stop tests ----------
no_action = holds[holds["action_recorded"] == "No"]
looks_easy = no_action[no_action["days_on_hold"] <= 3]   # what a model would learn from
review = no_action.sample(30, random_state=SEED)         # the 30-hold review
other = holds["release_reason"] == "Other"

print("Truly cleared within 3 days without help, by cause:")
print(holds.groupby("true_cause")["cleared_without_help_3d"].agg(["sum", "count", "mean"]).round(3))
print(f"All holds: {holds['cleared_without_help_3d'].mean():.1%}")
print(f"\nNo recorded action: {len(no_action)} of {n} ({len(no_action) / n:.1%})")
print(f"  of those, actually chased: {no_action['was_chased'].sum()} ({no_action['was_chased'].mean():.1%})")
print(f"No recorded action AND released within 3 days: {len(looks_easy)}")
print(f"  of those, actually chased: {looks_easy['was_chased'].sum()} ({looks_easy['was_chased'].mean():.1%})")
print(looks_easy.groupby("hold_reason")["was_chased"].agg(["sum", "count", "mean"]).round(3))
print(f"\nStop test 1 - chased in 30-hold review: {review['was_chased'].sum()} (stop at 10 or more)")
print(f"Stop test 2 - release reason 'Other': {other.mean():.1%} (stop above 50%)")
print(f"  'Other' releases explained by a late receipt: {(other & (true_fix == 'Receipt posted')).sum()} of {other.sum()}")
print(f"Stop test 3 - hold dates: {holds['hold_date'].min():%Y-%m-%d} to {holds['hold_date'].max():%Y-%m-%d}")
