"""
Step 4b: data quality scorecard for invoices (synthetic data).

Question: is the invoice data clean enough to trust before we measure anything?
Reads either a data folder (invoices.csv plus vendors, PO and receipt files)
or one flat AP extract that already has vendor, PO and receipt columns.
    python notebooks/04_data_quality.py                          # checks data/
    python notebooks/04_data_quality.py FOLDER                   # checks another copy
    python notebooks/04_data_quality.py data/invoices_dirty.csv  # checks a flat extract
"""
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

import pandas as pd

SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data"

# ---------- Assumptions you can change (choices, not facts) ----------
NAME_SIMILARITY = 0.90      # names this alike (0 to 1) after clean-up count as the same vendor
# Words that do not tell two vendors apart
NOISE_WORDS = {"inc", "ltd", "llc", "co", "corp", "company", "corporation", "limited", "the", "fictional"}

# ---------- Load: every check below uses the same five things ----------
# invoices, vendors (id and name), and for each invoice: PO date, receipt date, units of measure
if SOURCE.is_file():
    # Flat extract: one row per invoice, everything on the row
    invoices = pd.read_csv(SOURCE, parse_dates=["invoice_date", "po_date", "receipt_date"],
                           dtype={"invoice_number": str})
    vendors = invoices[["vendor_id", "vendor_name"]].drop_duplicates()
    po_date = invoices["po_date"]
    receipt_date = invoices["receipt_date"]
    uom = invoices[["invoice_uom", "po_uom"]] if {"invoice_uom", "po_uom"} <= set(invoices.columns) else None
else:
    # Data folder: join invoices to the PO and receipt files
    invoices = pd.read_csv(SOURCE / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
    vendors = pd.read_csv(SOURCE / "vendors.csv")
    pos = pd.read_csv(SOURCE / "purchase_orders.csv", parse_dates=["po_date"])
    receipts = pd.concat([pd.read_csv(SOURCE / f, parse_dates=["receipt_date"])
                          for f in ["goods_receipts.csv", "late_receipts.csv"] if (SOURCE / f).exists()])
    po_date = invoices["po_number"].map(pos.set_index("po_number")["po_date"])
    receipt_date = invoices["po_number"].map(receipts.groupby("po_number")["receipt_date"].min())
    uom = None              # no file in the folder carries a unit of measure

scorecard = []   # one row per check: name, PASS / FAIL / NOT TESTABLE, count, what the count means


def add(check, count, meaning, testable=True):
    status = "NOT TESTABLE" if not testable else ("PASS" if count == 0 else "FAIL")
    scorecard.append({"check": check, "result": status, "count": count if testable else "-", "meaning": meaning})


# ---------- 1. Missing values per column ----------
missing = invoices.isna().sum()
add("Missing values", int(missing.sum()), "blank cells in the invoice data")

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
no_po = po_date.isna()
before_po = invoices["invoice_date"] < po_date
add("Invoice before PO date", int(before_po.sum()), "invoices dated before their PO")

# ---------- 5. Receipt dates missing ----------
# Either the goods never came (the 3-way match working: check the credit) or nobody posted the receipt
no_receipt = receipt_date.isna()
add("Receipt date missing", int(no_receipt.sum()), "no receipt date (never received, or not posted)")

# ---------- 6. Unit of measure: PO against invoice ----------
if uom is not None:
    mismatch = uom["invoice_uom"].str.upper() != uom["po_uom"].str.upper()
    add("Unit-of-measure mismatch", int(mismatch.sum()), "invoices billed in a different unit from the PO")
else:
    add("Unit-of-measure mismatch", 0, "no unit-of-measure column in invoices or POs", testable=False)

# ---------- Scorecard ----------
print(f"DATA QUALITY SCORECARD: {len(invoices):,} invoices in {SOURCE.name}\n")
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
    print(f"\nNote: {int(no_po.sum())} invoices have no PO date, so their dates could not be compared")
