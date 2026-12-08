"""
Step 3: Phase II data review of quantity holds (synthetic data).

Question: on the day of the hold, can we tell which holds will clear
within three days without help?
Run 01 and 02 first, then:  python notebooks/03_review_quantity_holds.py
"""
from itertools import combinations
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
TARGET = 0.95       # Phase I target: 95% of "can wait" holds really clear
MIN_GROUP = 15      # ignore groups too small to mean anything

# ---------- 1. Which fields may we use? ----------
print("KNOWN ON HOLD DAY : vendor, category, PO, invoice, hold reason, hold date, billed and received so far")
print("KNOWN ONLY LATER  : release_date, release_reason, action_recorded, late_receipts.csv\n")

holds = pd.read_csv(DATA / "hold_history.csv", parse_dates=["hold_date", "release_date"])
holds = holds[holds["hold_reason"] == "QTY RECEIVED"]
df = (holds
      .merge(pd.read_csv(DATA / "invoices.csv", dtype={"invoice_number": str}), on="invoice_id", how="left")
      .merge(pd.read_csv(DATA / "purchase_orders.csv", parse_dates=["po_date"]).drop(columns="vendor_id"),
             on="po_number", how="left")
      .merge(pd.read_csv(DATA / "vendors.csv"), on="vendor_id", how="left")
      .sort_values(["hold_date", "hold_id"]).reset_index(drop=True))

# ---------- 2. Data quality ----------
print(f"Quantity holds: {len(df)}")
print(f"Missing values: {df.isna().sum().sum()}")
print(f"Repeated holds: {df['hold_id'].duplicated().sum()}")
print(f"Released before held: {(df['release_date'] < df['hold_date']).sum()}")
print(f"Held before the PO date: {(df['hold_date'] < df['po_date']).sum()}")
print(f"Release reason 'Other': {(df['release_reason'] == 'Other').mean():.1%}\n")

# ---------- 3. The outcome, as Oracle shows it ----------
# Later-known fields are allowed here: they define the ANSWER, they are not clues.
quick = (df["release_date"] - df["hold_date"]).dt.days <= 3
df["cleared"] = quick & (df["action_recorded"] == "No")
print(f"Looks self-clearing within 3 days: {df['cleared'].sum()} of {len(df)} ({df['cleared'].mean():.1%})\n")

# ---------- 4. Clues known on the hold day ----------
# How much of this invoice is not covered by goods received so far?
short_pct = (df["billed_to_date"] - df["received_to_date"]) / df["invoice_quantity"]
df["shortage"] = pd.cut(short_pct, [0, 0.25, 1, float("inf")], right=False,
                        labels=["under 25%", "25% to 99%", "nothing received"]).astype(str)
df["amount"] = pd.cut(df["invoice_amount"], [0, 1000, 10000, float("inf")],
                      labels=["under $1k", "$1k-10k", "over $10k"]).astype(str)
df["po_age"] = pd.cut((df["hold_date"] - df["po_date"]).dt.days, [-1, 14, 28, 1000],
                      labels=["0-14 days", "15-28 days", "29+ days"]).astype(str)
clues = ["shortage", "vendor_size", "category", "amount", "po_age"]

# Split by time: learn from the earlier half, test on the later half
half = len(df) // 2
early, later = df.iloc[:half], df.iloc[half:]
print(f"Share that cleared, by clue (earlier {len(early)} holds vs later {len(later)}):")
for clue in clues:
    print(pd.DataFrame({
        "holds": df.groupby(clue).size(),
        "all": df.groupby(clue)["cleared"].mean(),
        "earlier": early.groupby(clue)["cleared"].mean(),
        "later": later.groupby(clue)["cleared"].mean(),
    }).round(2).to_string(), "\n")

# ---------- 5. Luck test: best group in the earlier half, checked on the later half ----------
best = None
for pair in combinations(clues, 2):
    for values, group in early.groupby(list(pair)):
        if len(group) >= MIN_GROUP and (best is None or group["cleared"].mean() > best[2]):
            best = (pair, values, group["cleared"].mean(), len(group))
pair, values, early_rate, early_n = best
in_best = (later[pair[0]] == values[0]) & (later[pair[1]] == values[1])
print(f"Best-looking group: {pair[0]} = {values[0]}, {pair[1]} = {values[1]}")
print(f"  earlier half: {early_rate:.1%} of {early_n} cleared")
print(f"  later half:   {later.loc[in_best, 'cleared'].mean():.1%} of {in_best.sum()} cleared")
print(f"  target:       {TARGET:.0%}\n")

# ---------- 6. The cheat: a "prediction" that peeks at the release date ----------
peek = (later["release_date"] - later["hold_date"]).dt.days <= 3
print(f"Cheating rule (released within 3 days): {later.loc[peek, 'cleared'].mean():.1%} "
      f"of {peek.sum()} cleared, finding {peek[later['cleared']].mean():.0%} of self-clearing holds\n")

# ---------- 7. Only now open the answer key ----------
truth = df.merge(pd.read_csv(DATA / "hold_answer_key.csv"), on="hold_id")
print("ANSWER KEY CHECK")
print(f"  Truly self-clearing: {truth['cleared_without_help_3d'].sum()} (Oracle suggested {truth['cleared'].sum()})")
print(truth.groupby("shortage")["cleared_without_help_3d"].agg(["size", "mean"]).round(3).to_string())
