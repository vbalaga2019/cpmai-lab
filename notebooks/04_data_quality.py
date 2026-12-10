"""
Step 4b: data quality scorecard for invoices.csv (synthetic data).

Question: is the invoice data clean enough to trust before we measure anything?
Some checks need another file: vendor names (vendors.csv), PO dates
(purchase_orders.csv) and receipt dates (goods_receipts.csv, late_receipts.csv).
    python notebooks/04_data_quality.py            # checks data/
    python notebooks/04_data_quality.py FOLDER     # checks another copy
"""
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

import pandas as pd

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data"

# ---------- Assumptions you can change (choices, not facts) ----------
NAME_SIMILARITY = 0.90      # names this alike (0 to 1) after clean-up count as the same vendor
# Words that do not tell two vendors apart
NOISE_WORDS = {"inc", "ltd", "llc", "co", "corp", "company", "corporation", "limited", "the", "fictional"}

invoices = pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
vendors = pd.read_csv(DATA / "vendors.csv")
pos = pd.read_csv(DATA / "purchase_orders.csv", parse_dates=["po_date"])
receipts = pd.concat([pd.read_csv(DATA / f, parse_dates=["receipt_date"])
                      for f in ["goods_receipts.csv", "late_receipts.csv"] if (DATA / f).exists()])

scorecard = []   # one row per check: name, PASS / FAIL / NOT TESTABLE, count, what the count means


def add(check, count, meaning, testable=True):
    status = "NOT TESTABLE" if not testable else ("PASS" if count == 0 else "FAIL")
    scorecard.append({"check": check, "result": status, "count": count if testable else "-", "meaning": meaning})


# ---------- 1. Missing values per column ----------
missing = invoices.isna().sum()
add("Missing values", int(missing.sum()), "blank cells in invoices.csv")

# ---------- 2. Vendor names that differ only in spelling or case ----------
def clean_name(name):
    """Lower case, drop punctuation and words like Inc or Ltd."""
    words = re.sub(r"[^a-z0-9 ]", " ", str(name).lower()).split()
    return " ".join(w for w in words if w not in NOISE_WORDS)

used = vendors[vendors["vendor_id"].isin(invoices["vendor_id"])].copy()   # vendors on our invoices
used["clean"] = used["vendor_name"].map(clean_name)
lookalikes = [(a.vendor_id, a.vendor_name, b.vendor_id, b.vendor_name)
              for a, b in combinations(used.itertuples(), 2)
              if SequenceMatcher(None, a.clean, b.clean).ratio() >= NAME_SIMILARITY]
add("Look-alike vendor names", len(lookalikes), "pairs of vendor IDs with near-identical names")

# ---------- 3. Negative or zero amounts ----------
bad_amount = invoices["invoice_amount"] <= 0
add("Negative or zero amounts", int(bad_amount.sum()), "invoices with amount of $0 or less")

# ---------- 4. Invoice dated before its PO ----------
with_po = invoices.merge(pos[["po_number", "po_date"]], on="po_number", how="left")
no_po = with_po["po_date"].isna()
before_po = with_po["invoice_date"] < with_po["po_date"]
add("Invoice before PO date", int(before_po.sum()), "invoices dated before their PO")

# ---------- 5. Receipt dates missing ----------
# An invoice's PO should have at least one receipt with a date (on time or late)
dated_pos = set(receipts.loc[receipts["receipt_date"].notna(), "po_number"])
no_receipt = ~invoices["po_number"].isin(dated_pos)
# A fail here is often the 3-way match working: goods never came, so check the credit
add("Receipt date missing", int(no_receipt.sum()), "invoices for goods never received (check the credit)")

# ---------- 6. Unit of measure: PO against invoice ----------
# Only testable if both files carry a unit-of-measure column
uom_cols = [c for c in ["uom", "unit_of_measure"] if c in invoices.columns and c in pos.columns]
if uom_cols:
    col = uom_cols[0]
    pair = invoices.merge(pos[["po_number", col]], on="po_number", suffixes=("_inv", "_po"))
    mismatch = pair[f"{col}_inv"].str.upper() != pair[f"{col}_po"].str.upper()
    add("Unit-of-measure mismatch", int(mismatch.sum()), "invoices billed in a different unit from the PO")
else:
    add("Unit-of-measure mismatch", 0, "no unit-of-measure column in invoices or POs", testable=False)

# ---------- Scorecard ----------
print(f"DATA QUALITY SCORECARD: {len(invoices):,} invoices in {DATA.name}/\n")
print(pd.DataFrame(scorecard).to_string(index=False))

# ---------- Details for anything that failed ----------
if missing.sum():
    print("\nMissing values by column:")
    print(missing[missing > 0].to_string())
if lookalikes:
    print("\nLook-alike vendor names:")
    for a_id, a_name, b_id, b_name in lookalikes:
        print(f"   {a_id} {a_name}  <->  {b_id} {b_name}")
if no_po.any():
    print(f"\nNote: {int(no_po.sum())} invoices point to a PO that is not in purchase_orders.csv, "
          "so their dates could not be compared")
