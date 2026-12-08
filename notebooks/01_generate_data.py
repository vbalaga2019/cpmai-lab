"""
Step 1: Create a synthetic Procure-to-Pay (P2P) practice dataset.

All data is made up. Run from anywhere:  python notebooks/01_generate_data.py
Output goes to data/: vendors, purchase_orders, goods_receipts, invoices, answer_key
"""
from pathlib import Path

import numpy as np
import pandas as pd

# ---------- Settings you can change ----------
SEED = 42                # same seed = same data every run
N_VENDORS = 100
N_INVOICES = 5000
N_PRICE = 400            # price variance exceptions
N_SHORT = 325            # quantity short exceptions
N_DUPLICATE = 175        # duplicate invoices
PRICE_TOLERANCE = 0.02   # the match allows up to 2% above the PO price

N_POS = N_INVOICES - N_DUPLICATE   # one original invoice per PO, plus duplicates
DATA = Path(__file__).resolve().parent.parent / "data"
rng = np.random.default_rng(SEED)


def format_invoice_number(base, style):
    """Write the same invoice number in one of four styles.
    All invoices use these styles, so the style alone never reveals a duplicate."""
    return [f"INV-{base}", f"INV{base}", f"INV-0{base}", f"{base}"][style]


def random_days(low, high, count):
    """Random number of days from low to high, inclusive."""
    return pd.to_timedelta(rng.integers(low, high + 1, count), unit="D")


# ---------- 1. Vendors ----------
categories = ["Raw Materials", "MRO", "IT", "Packaging", "Office Supplies"]
first = ["Alder", "Birch", "Cedar", "Delta", "Ember", "Falcon", "Granite", "Harbor", "Iris", "Juniper"]
second = ["Supply", "Industrial", "Trading", "Partners", "Products",
          "Works", "Group", "Solutions", "Distribution", "Materials"]
names = [f"{a} {b} (Fictional)" for a in first for b in second]   # 100 unique names

vendors = pd.DataFrame({
    "vendor_id": [f"V{i:03d}" for i in range(1, N_VENDORS + 1)],
    "vendor_name": rng.permutation(names)[:N_VENDORS],
    "vendor_size": rng.choice(["Small", "Medium", "Large"], N_VENDORS, p=[0.5, 0.3, 0.2]),
    "category": rng.choice(categories, N_VENDORS),
})

# ---------- 2. Purchase orders (one line each) ----------
# Larger vendors receive more POs
volume = vendors["vendor_size"].map({"Small": 1, "Medium": 2, "Large": 4})
pos = pd.DataFrame({
    "po_number": [f"PO{i}" for i in range(100001, 100001 + N_POS)],
    "vendor_id": rng.choice(vendors["vendor_id"], N_POS, p=volume / volume.sum()),
    "po_date": pd.Timestamp("2025-01-01") + random_days(0, 364, N_POS),
    "po_quantity": rng.integers(20, 501, N_POS),
    "po_unit_price": rng.uniform(5, 200, N_POS).round(2),
})

# ---------- 3. Choose which POs go wrong ----------
# The hidden pattern: some vendor sizes and categories carry more risk
info = pos.merge(vendors, on="vendor_id", how="left")
price_risk = info["category"].map(
    {"Raw Materials": 4, "MRO": 2, "IT": 1, "Packaging": 1, "Office Supplies": 1})
short_risk = (info["vendor_size"].map({"Small": 3, "Medium": 1.5, "Large": 1})
              * info["category"].map(
    {"Raw Materials": 1, "MRO": 1, "IT": 1, "Packaging": 2, "Office Supplies": 1}))
duplicate_risk = info["vendor_size"].map({"Small": 4, "Medium": 2, "Large": 1})

cause = pd.Series("clean", index=pos.index)


def pick_clean(count, risk):
    """Pick POs that have no problem yet; higher risk = more likely to be picked."""
    weights = risk[cause == "clean"]
    return rng.choice(weights.index, count, replace=False, p=weights / weights.sum())


cause.loc[pick_clean(N_PRICE, price_risk)] = "price_variance"
cause.loc[pick_clean(N_SHORT, short_risk)] = "quantity_short"
to_duplicate = pick_clean(N_DUPLICATE, duplicate_risk)   # the originals stay clean

# ---------- 4. Goods receipts ----------
received_share = np.where(cause == "quantity_short", rng.uniform(0.50, 0.95, N_POS), 1.0)
receipts = pd.DataFrame({
    "receipt_number": [f"GR{i}" for i in range(500001, 500001 + N_POS)],
    "po_number": pos["po_number"],
    "receipt_date": pos["po_date"] + random_days(3, 30, N_POS),
    "received_quantity": np.floor(pos["po_quantity"] * received_share).astype(int),
})

# ---------- 5. Invoices ----------
# About 60% of normal invoices match the PO price exactly; the rest are within 1.5%
small_difference = np.where(rng.random(N_POS) < 0.6, 0, rng.uniform(-0.015, 0.015, N_POS))
price_change = np.where(cause == "price_variance", rng.uniform(0.03, 0.15, N_POS), small_difference)

invoices = pd.DataFrame({
    "base": rng.permutation(np.arange(20001, 20001 + N_POS)),
    "style": rng.integers(0, 4, N_POS),
    "vendor_id": pos["vendor_id"],
    "po_number": pos["po_number"],
    "invoice_date": receipts["receipt_date"] + random_days(0, 10, N_POS),
    "invoice_quantity": pos["po_quantity"],
    "invoice_unit_price": (pos["po_unit_price"] * (1 + price_change)).round(2),
    "true_cause": cause,
})

# A duplicate is the same bill sent again, later, with the number written differently
duplicates = invoices.loc[to_duplicate].copy()
duplicates["style"] = (duplicates["style"] + rng.integers(1, 4, N_DUPLICATE)) % 4
duplicates["invoice_date"] += random_days(5, 45, N_DUPLICATE)
duplicates["true_cause"] = "duplicate"

# Shuffle, then sort by date, so row order and invoice_id do not give away the answer
invoices = pd.concat([invoices, duplicates]).sample(frac=1, random_state=SEED)
invoices = invoices.sort_values("invoice_date", kind="stable").reset_index(drop=True)
invoices["invoice_id"] = [f"I{i:05d}" for i in range(1, N_INVOICES + 1)]
invoices["invoice_number"] = [
    format_invoice_number(b, s) for b, s in zip(invoices["base"], invoices["style"])]
invoices["invoice_amount"] = (
    invoices["invoice_quantity"] * invoices["invoice_unit_price"]).round(2)

# ---------- 6. Save (the cause goes ONLY in the answer key) ----------
DATA.mkdir(exist_ok=True)
vendors.to_csv(DATA / "vendors.csv", index=False)
pos.to_csv(DATA / "purchase_orders.csv", index=False)
receipts.to_csv(DATA / "goods_receipts.csv", index=False)
invoices[["invoice_id", "invoice_number", "vendor_id", "po_number", "invoice_date",
          "invoice_quantity", "invoice_unit_price", "invoice_amount"]
         ].to_csv(DATA / "invoices.csv", index=False)
invoices[["invoice_id", "true_cause"]].to_csv(DATA / "answer_key.csv", index=False)

# ---------- 7. Check: can simple rules find what we planted? ----------
# Read the saved files back, as an analyst would, and apply plain match rules
check = (pd.read_csv(DATA / "invoices.csv")
         .merge(pd.read_csv(DATA / "purchase_orders.csv").drop(columns="vendor_id"), on="po_number")
         .merge(pd.read_csv(DATA / "goods_receipts.csv"), on="po_number")
         .merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
         .sort_values(["invoice_date", "invoice_id"]))

price_rule = check["invoice_unit_price"] > check["po_unit_price"] * (1 + PRICE_TOLERANCE)
short_rule = check["received_quantity"] < check["invoice_quantity"]
# Repeat rule: an earlier invoice has the same PO, quantity and price
repeat_rule = check.duplicated(["po_number", "invoice_quantity", "invoice_unit_price"])

found = np.select([price_rule, short_rule, repeat_rule],
                  ["price_variance", "quantity_short", "duplicate"], default="clean")
assert len(check) == N_INVOICES, "Expected exactly 5,000 invoices"
assert (found == check["true_cause"]).all(), "Rules and answer key disagree"

is_exception = check["true_cause"] != "clean"
one_at_a_time = (price_rule | short_rule).sum()
by_vendor = is_exception.groupby(check["vendor_id"]).sum().sort_values(ascending=False)

print(check["true_cause"].value_counts().to_string())
print(f"\nException rate: {is_exception.mean():.1%}")
print(f"Caught checking each invoice on its own: {one_at_a_time} of {is_exception.sum()} "
      f"({one_at_a_time / is_exception.sum():.1%})")
print(f"Caught after adding the repeat rule: {(found != 'clean').sum()} of {is_exception.sum()}")
print(f"Share of exceptions from the 20 vendors with the most: "
      f"{by_vendor.head(20).sum() / is_exception.sum():.1%}")
print(f"Value of duplicate invoices: "
      f"${check.loc[check['true_cause'] == 'duplicate', 'invoice_amount'].sum():,.0f}")
