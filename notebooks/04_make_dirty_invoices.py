"""
Step 4d: make data/invoices_dirty.csv, a flat AP extract (invoice + vendor + PO + receipt)
with known problems injected, to test 04_data_quality.py. Synthetic data only.
Six announced problems, plus five hidden kinds the checker does not test for.
The answer key (which row has which problem) goes to data/invoices_dirty_answer_key.csv.
    python notebooks/04_make_dirty_invoices.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
KEY = DATA / "invoices_dirty_answer_key.csv"
rng = np.random.default_rng(2026)

# ---------- 1. Build the clean flat extract ----------
inv = pd.read_csv(DATA / "invoices.csv", dtype={"invoice_number": str})
vendors = pd.read_csv(DATA / "vendors.csv")
pos = pd.read_csv(DATA / "purchase_orders.csv")
receipts = pd.concat([pd.read_csv(DATA / f) for f in ["goods_receipts.csv", "late_receipts.csv"]])
first_receipt = receipts.groupby("po_number")["receipt_date"].min()

# Each PO gets a unit of measure; the invoice normally matches it
po_uom = pd.Series(rng.choice(["EA", "BOX", "CS", "KG"], len(pos), p=[0.6, 0.2, 0.15, 0.05]),
                   index=pos["po_number"])

df = (inv.merge(vendors[["vendor_id", "vendor_name"]], on="vendor_id")
         .merge(pos[["po_number", "po_date"]], on="po_number"))
df["po_uom"] = df["po_number"].map(po_uom)
df["invoice_uom"] = df["po_uom"]
df["receipt_date"] = df["po_number"].map(first_receipt)          # 8 genuinely have none
df = df[["invoice_id", "invoice_number", "vendor_id", "vendor_name", "po_number", "po_date",
         "po_uom", "invoice_date", "invoice_uom", "invoice_quantity", "invoice_unit_price",
         "invoice_amount", "receipt_date"]].sort_values("invoice_id").reset_index(drop=True)

# Rows with a receipt, so every injection hits a different, otherwise clean row
pool = list(rng.permutation(df.index[df["receipt_date"].notna()]))
take = lambda n: [pool.pop() for _ in range(n)]
key = []   # (invoice_id, problem, detail)

# ---------- 2. The six announced problems ----------
# 30 duplicate vendors: same supplier set up again under a new ID with a variant name
def variant(name, i):
    base = name.replace(" (Fictional)", "")
    forms = [base.upper(), base.lower(), base + " Inc.", base + ", Ltd", base.replace(" ", "  "),
             base[:-1], base[:3] + base[4:], base + " Co", base.replace("o", "0", 1), base + "."]
    return forms[i % len(forms)] + " (Fictional)"

originals = vendors.sample(30, random_state=1)
for i, v in enumerate(originals.itertuples()):
    new_id, new_name = f"V9{i:02d}", variant(v.vendor_name, i)
    candidates = [r for r in pool if df.at[r, "vendor_id"] == v.vendor_id][:2] or take(1)
    for r in candidates:
        if r in pool:
            pool.remove(r)
        df.loc[r, ["vendor_id", "vendor_name"]] = [new_id, new_name]
        key.append((df.at[r, "invoice_id"], "duplicate vendor", f"{new_id} copies {v.vendor_id}"))

for r in take(50):                                                   # 50 blank receipt dates
    df.at[r, "receipt_date"] = None
    key.append((df.at[r, "invoice_id"], "blank receipt date", ""))

for r in take(20):                                                   # 20 billed in EA, PO in BOX
    df.loc[r, ["po_uom", "invoice_uom"]] = ["BOX", "EA"]
    df.at[r, "invoice_quantity"] *= 12
    df.at[r, "invoice_unit_price"] = round(df.at[r, "invoice_unit_price"] / 12, 4)
    key.append((df.at[r, "invoice_id"], "unit of measure", "EA against BOX"))

for r in take(10):                                                   # 10 credit memos keyed as invoices
    df.at[r, "invoice_amount"] *= -1
    df.at[r, "invoice_quantity"] *= -1
    key.append((df.at[r, "invoice_id"], "negative amount", ""))

for r in take(15):                                                   # 15 after-the-fact POs
    df.at[r, "invoice_date"] = (pd.Timestamp(df.at[r, "po_date"])
                                - pd.Timedelta(days=int(rng.integers(1, 30)))).strftime("%Y-%m-%d")
    key.append((df.at[r, "invoice_id"], "invoice before PO", ""))

# ---------- 3. The five hidden kinds ----------
# H1 duplicate invoice: same vendor, number and amount entered again under a new ID
for n, r in enumerate(take(4)):
    copy = df.loc[r].copy()
    copy["invoice_id"] = f"I9{n:04d}"
    df = pd.concat([df, copy.to_frame().T], ignore_index=True)
    key.append((copy["invoice_id"], "HIDDEN duplicate invoice", f"copy of {df.at[r, 'invoice_id']}"))

# H2 amount does not equal quantity x unit price
for r in take(6):
    df.at[r, "invoice_amount"] = round(df.at[r, "invoice_amount"] * float(rng.choice([0.9, 1.1, 1.25])), 2)
    key.append((df.at[r, "invoice_id"], "HIDDEN amount not qty x price", ""))

# H3 invoice dated in the future
for r in take(3):
    df.at[r, "invoice_date"] = "2027-0" + str(int(rng.integers(3, 9))) + "-15"
    key.append((df.at[r, "invoice_id"], "HIDDEN future invoice date", ""))

# H4 invoice number in a different format (breaks exact duplicate matching)
for r in take(5):
    df.at[r, "invoice_number"] = " " + df.at[r, "invoice_number"].lower().replace("inv", "inv-")
    key.append((df.at[r, "invoice_id"], "HIDDEN invoice number format", ""))

# H5 decimal slip: unit price keyed 100 times too high, amount follows
for r in take(3):
    df.at[r, "invoice_unit_price"] = round(df.at[r, "invoice_unit_price"] * 100, 2)
    df.at[r, "invoice_amount"] = round(df.at[r, "invoice_amount"] * 100, 2)
    key.append((df.at[r, "invoice_id"], "HIDDEN decimal slip in price", ""))

df.sort_values("invoice_id").to_csv(DATA / "invoices_dirty.csv", index=False)
pd.DataFrame(key, columns=["invoice_id", "problem", "detail"]).to_csv(KEY, index=False)
print(f"Wrote {len(df)} rows to data/invoices_dirty.csv; answer key: {len(key)} rows")
