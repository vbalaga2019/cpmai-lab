"""
Step 8 (Phase III): which features help predict that a hold clears by itself?

Question: "Will this quantity-received hold clear within 3 days with nobody chasing it?"
We build 4 features, split the holds into groups, and compare how often each group clears alone.
All data is synthetic. Run after 02_generate_holds.py:
    python notebooks/08_feature_test.py
"""
from pathlib import Path

import pandas as pd

# ---------- Assumptions you can change (choices, not facts) ----------
TARGET = 0.95         # a group must clear alone this often before AP can safely wait
EARLY_SHARE = 0.70    # find the pattern in the first 70% of holds, test it on the rest
MIN_GROUP = 20        # ignore groups with fewer early holds than this

DATA = Path(__file__).resolve().parent.parent / "data"

# ---------- 1. Load ----------
holds = pd.read_csv(DATA / "hold_history.csv", parse_dates=["hold_date"])
truth = pd.read_csv(DATA / "hold_answer_key.csv")   # used only to score, never as a feature
orders = pd.read_csv(DATA / "purchase_orders.csv")[["po_number", "po_unit_price"]]
invoices = (pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"])
            .merge(orders, on="po_number")
            .sort_values("invoice_id"))             # same order the matching step used

# ---------- 2. Build features from facts known on the hold day ----------
# Feature 1: price variance against the PO
invoices["price_variance"] = invoices["invoice_unit_price"] / invoices["po_unit_price"] - 1

# Feature 3: has this PO already been billed for the same quantity at the same price?
invoices["duplicate"] = invoices.duplicated(["po_number", "invoice_quantity", "invoice_unit_price"])

# Feature 4: supplier's hold rate, counting only invoices dated BEFORE this one
invoices["held"] = invoices["invoice_id"].isin(holds["invoice_id"])
daily = invoices.groupby(["vendor_id", "invoice_date"])["held"].agg(["sum", "count"])
before = daily.groupby("vendor_id").cumsum() - daily          # take out the same day
before["past_hold_rate"] = before["sum"] / before["count"]    # blank if no history yet
invoices = invoices.merge(before["past_hold_rate"].reset_index(), on=["vendor_id", "invoice_date"])

data = (holds[holds["hold_reason"] == "QTY RECEIVED"]
        .merge(invoices.drop(columns="held"), on="invoice_id")
        .merge(truth, on="hold_id")
        .sort_values(["hold_date", "hold_id"]).reset_index(drop=True))

# Feature 2: how much of this invoice has not been received yet
data["share_missing"] = (data["billed_to_date"] - data["received_to_date"]) / data["invoice_quantity"]

# ---------- 3. Split by time, then put each feature into plain groups ----------
cut = int(len(data) * EARLY_SHARE)
data["period"] = ["early" if i < cut else "later" for i in range(len(data))]
typical_rate = data.loc[data["period"] == "early", "past_hold_rate"].median()

groups = {
    "Price variance": (data["price_variance"] > 0).map({True: "above PO price", False: "at or below PO price"}),
    "Share not yet received": pd.cut(data["share_missing"], [0, 0.25, 1, float("inf")], right=False,
                                     labels=["under 25%", "25% to 99%", "100% or more"]).astype(str),
    "Possible duplicate": data["duplicate"].map({True: "yes", False: "no"}),
    "Supplier past hold rate": (data["past_hold_rate"] > typical_rate).map(
        {True: "above typical", False: "typical or below"}).mask(data["past_hold_rate"].isna(), "no history"),
}

# ---------- 4. Compare the groups ----------
print(f"Quantity-received holds: {len(data)} ({cut} early, {len(data) - cut} later, "
      f"later starts {data.loc[cut, 'hold_date']:%Y-%m-%d})")
print("Cleared alone within 3 days: " + ", ".join(
    f"{period} {rate:.0%}" for period, rate in
    data.groupby("period")["cleared_without_help_3d"].mean().items()) + "\n")

best = None
for name, group in groups.items():
    table = data.groupby([group.rename("group"), "period"])["cleared_without_help_3d"].agg(
        ["sum", "count"]).unstack(fill_value=0)
    print(name)
    for label, row in table.iterrows():
        rates = {p: (row["sum", p] / row["count", p] if row["count", p] else float("nan")) for p in ("early", "later")}
        print(f"   {label:22} early {row['sum', 'early']:3} of {row['count', 'early']:3} ({rates['early']:4.0%})"
              f"   later {row['sum', 'later']:3} of {row['count', 'later']:3} ({rates['later']:4.0%})")
        # Choose the best group on EARLY holds only, so the later holds are a fair test
        if row["count", "early"] >= MIN_GROUP and (best is None or rates["early"] > best[2]):
            best = (name, label, rates["early"], rates["later"], row["sum", "later"], row["count", "later"])
    print()

# ---------- 5. Verdict ----------
name, label, early, later, cleared, count = best
print(f"Best group on early holds: {name} = {label} ({early:.0%})")
print(f"Same group on later holds: {cleared} of {count} ({later:.0%}), target {TARGET:.0%}: "
      f"{'MET' if later >= TARGET else 'NOT MET'}")
