"""
Rules-only benchmark: no machine learning (synthetic data).

Question: how well do three simple rules find invoice exceptions?
Any AI tool must beat this result by enough to cover its cost.
Run:  python notebooks/03_rules_benchmark.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
PRICE_TOLERANCE = 0.02     # flag if the price differs from the PO by more than 2%
DUPLICATE_WINDOW_DAYS = 60 # flag the same vendor and amount seen within this many days

# ---------- 1. Data: each invoice next to its PO ----------
inv = (pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"])
       .merge(pd.read_csv(DATA / "purchase_orders.csv").drop(columns="vendor_id"), on="po_number")
       .sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True))
receipts = pd.concat([pd.read_csv(DATA / f, parse_dates=["receipt_date"])
                      for f in ["goods_receipts.csv", "late_receipts.csv"]])

# ---------- 2. Rule 1: price differs from the PO by more than 2% ----------
price_gap = (inv["invoice_unit_price"] - inv["po_unit_price"]).abs() / inv["po_unit_price"]
inv["price_rule"] = price_gap > PRICE_TOLERANCE

# ---------- 3. Rule 2: more billed than received so far ----------
# Running match: everything billed on the PO up to this invoice,
# against everything received on the PO by the invoice date.
inv["billed_to_date"] = inv.groupby("po_number")["invoice_quantity"].cumsum()
received = inv[["invoice_id", "po_number", "invoice_date"]].merge(receipts, on="po_number", how="left")
received = received[received["receipt_date"] <= received["invoice_date"]]
inv["received_to_date"] = (inv["invoice_id"].map(received.groupby("invoice_id")["received_quantity"].sum())
                           .fillna(0))
inv["quantity_rule"] = inv["billed_to_date"] > inv["received_to_date"]

# ---------- 4. Rule 3: same vendor and amount in the last 60 days, AND over-billed ----------
# Copies arrive weeks later, so the date cannot be part of the match.
# Split deliveries also repeat the amount, but they never add up to more than
# was ordered. A copy bills the same goods twice, so it pushes billing over the PO.
last_seen = inv.groupby(["vendor_id", "invoice_amount"])["invoice_date"].shift()
same_amount_recently = (inv["invoice_date"] - last_seen).dt.days <= DUPLICATE_WINDOW_DAYS
over_billed = inv["billed_to_date"] > inv["po_quantity"]
inv["duplicate_rule"] = same_amount_recently & over_billed

rules = ["price_rule", "quantity_rule", "duplicate_rule"]
inv["flagged"] = inv[rules].any(axis=1)
print(f"Invoices checked: {len(inv):,}")
print(f"Flagged by any rule: {inv['flagged'].sum():,}")
print(inv[rules].sum().to_string(), "\n")

# ---------- 5. Only now open the answer key ----------
inv = inv.merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
real = inv["true_cause"] != "clean"

print("SCORE")
print(f"  Real exceptions caught:     {inv.loc[real, 'flagged'].sum()} of {real.sum()} "
      f"({inv.loc[real, 'flagged'].mean():.1%})")
print(f"  Good invoices wrongly flagged: {inv.loc[~real, 'flagged'].sum()} of {(~real).sum()} "
      f"({inv.loc[~real, 'flagged'].mean():.1%})")
print(f"  Flags that are real:        {real[inv['flagged']].mean():.1%}\n")

print("CAUGHT, BY TRUE CAUSE (any rule, then each rule)")
print(inv.groupby("true_cause")[["flagged"] + rules].sum()
      .assign(total=inv.groupby("true_cause").size()).to_string())
