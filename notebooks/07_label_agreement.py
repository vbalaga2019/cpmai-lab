"""
Step 7: how well do two labelers agree, and how close is each to the truth? (synthetic data)

Labeler 1: the program manager, by hand, from the sheet (data/sample50_to_label.csv, my_label).
Labeler 2: Claude, by written rules plus a look at other invoices on the same PO.
           The answer key is NOT used to make these labels, only to score them.
Truth:     data/answer_key.csv
    python notebooks/07_label_agreement.py
"""
from itertools import combinations
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
PRICE_TOLERANCE = 0.02      # the match allows up to 2% above the PO price

# ---------- 1. Everything a careful labeler can look up in the system ----------
inv = pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
inv = inv.sort_values("invoice_id").merge(pd.read_csv(DATA / "purchase_orders.csv"), on=["po_number", "vendor_id"])
rec = pd.read_csv(DATA / "goods_receipts.csv", parse_dates=["receipt_date"])     # on time receipts only
both = inv[["invoice_id", "po_number", "invoice_date"]].merge(rec, on="po_number")
received = both[both["receipt_date"] <= both["invoice_date"]].groupby("invoice_id")["received_quantity"].sum()
inv["received"] = inv["invoice_id"].map(received).fillna(0)
inv["billed"] = inv.groupby("po_number")["invoice_quantity"].cumsum()           # including this invoice
digits = inv["invoice_number"].str.replace(r"\D", "", regex=True).astype(int)  # INV-01042 -> 1042

# ---------- 2. Claude's labels: written rules, in order ----------
same_number = inv.assign(d=digits).duplicated(["vendor_id", "d"])               # earlier invoice, same number
repeat = inv.duplicated(["po_number", "invoice_quantity", "invoice_unit_price"])  # earlier, same qty and price
over_received = inv["billed"] > inv["received"]
over_price = inv["invoice_unit_price"] > (inv["po_unit_price"] * (1 + PRICE_TOLERANCE)).round(6)
inv["claude_label"] = "clean"
inv.loc[over_received, "claude_label"] = "quantity_short"
inv.loc[over_price, "claude_label"] = "price_variance"
inv.loc[same_number | (repeat & over_received), "claude_label"] = "duplicate"

# ---------- 3. Put the three side by side for the same 50 invoices ----------
sheet = pd.read_csv(DATA / "sample50_to_label.csv")
labels = (sheet[["row", "invoice_id", "my_label"]]
          .assign(my_label=lambda d: d["my_label"].str.strip().str.lower())
          .merge(inv[["invoice_id", "claude_label"]], on="invoice_id")
          .merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
          .rename(columns={"my_label": "PM", "claude_label": "Claude", "true_cause": "Answer key"}))
labels.to_csv(DATA / "sample50_three_labels.csv", index=False)

# ---------- 4. Agreement for each pair ----------
print("AGREEMENT ON 50 INVOICES")
for a, b in combinations(["PM", "Claude", "Answer key"], 2):
    agree = (labels[a] == labels[b]).sum()
    print(f"   {a:7} vs {b:11} {agree:2} of 50 ({agree / 50:.0%})")
everyone_clean = (labels["Answer key"] == "clean").sum()
print(f"   For scale: labeling every invoice 'clean' agrees with the key on {everyone_clean} of 50 "
      f"({everyone_clean / 50:.0%})")

print("\nWHERE THEY DIFFER")
differ = labels[(labels["PM"] != labels["Claude"]) | (labels["Claude"] != labels["Answer key"])]
print(differ.to_string(index=False))
