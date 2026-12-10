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
# Legal words that do not tell two vendors apart
NOISE_WORDS = {"inc", "ltd", "llc", "co", "corp", "company", "corporation", "limited", "the"}
# Labels on every name: always ignore, or the shared text makes different vendors look alike
ALWAYS_IGNORE = {"fictional"}
AMOUNT_TOLERANCE = 0.01     # amount may differ from quantity x price by 1% (rounding)
PRICE_LIMIT = 5             # unit price this many times the PO price or more looks like a keying slip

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
    # The extract has no PO price, so look it up in the PO file beside it, if there is one
    po_file = SOURCE.parent / "purchase_orders.csv"
    po_price = (invoices["po_number"].map(pd.read_csv(po_file).set_index("po_number")["po_unit_price"])
                if po_file.exists() else None)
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
    po_price = invoices["po_number"].map(pos.set_index("po_number")["po_unit_price"])

scorecard = []   # one row per check: name, PASS / FAIL / NOT TESTABLE, count, what the count means


def add(check, count, meaning, testable=True):
    status = "NOT TESTABLE" if not testable else ("PASS" if count == 0 else "FAIL")
    scorecard.append({"check": check, "result": status, "count": count if testable else "-", "meaning": meaning})


# ---------- 1. Missing values per column ----------
missing = invoices.isna().sum()
add("Missing values", int(missing.sum()), "blank cells in the invoice data")

# ---------- 2. Vendor names that differ only in spelling or case ----------
def clean_name(name, drop_noise=True):
    """Lower case, drop punctuation and labels and, if asked, words like Inc or Ltd."""
    words = re.sub(r"[^a-z0-9 ]", " ", str(name).lower()).split()
    return " ".join(w for w in words if w not in ALWAYS_IGNORE and not (drop_noise and w in NOISE_WORDS))


def alike(a, b):
    return SequenceMatcher(None, a, b).ratio() >= NAME_SIMILARITY


used = vendors[vendors["vendor_id"].isin(invoices["vendor_id"])].copy()   # vendors on our invoices
used["clean"] = used["vendor_name"].map(clean_name)
used["full"] = used["vendor_name"].map(lambda n: clean_name(n, drop_noise=False))
# Compare twice: without words like "Company" (catches "Acme Ltd" = "ACME")
# and with them (catches a typo inside the word itself, "Cedar Compan" = "Cedar Company")
lookalikes = [(a.vendor_id, a.vendor_name, b.vendor_id, b.vendor_name)
              for a, b in combinations(used.itertuples(), 2)
              if alike(a.clean, b.clean) or alike(a.full, b.full)]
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

# ---------- 7. Duplicate invoices ----------
# Standardize the number first, so " inv-12345" and "INV12345" count as the same invoice
number = invoices["invoice_number"].fillna("").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
same_invoice = pd.DataFrame({"vendor": invoices["vendor_id"], "number": number,
                             "amount": invoices["invoice_amount"]}).duplicated()   # the first copy is not counted
add("Duplicate invoices", int(same_invoice.sum()), "extra copies: same vendor, number and amount")

# ---------- 8. Amount does not equal quantity x price ----------
expected = invoices["invoice_quantity"] * invoices["invoice_unit_price"]
off = (invoices["invoice_amount"] - expected).abs() > AMOUNT_TOLERANCE * expected.abs()
add("Amount not quantity x price", int(off.sum()), f"amount off by more than {AMOUNT_TOLERANCE:.0%}")

# ---------- 9. Invoice dated in the future ----------
future = invoices["invoice_date"] > pd.Timestamp.today().normalize()
add("Future invoice date", int(future.sum()), "invoices dated after today")

# ---------- 10. Invoice number keyed untidily ----------
# Suppliers each number invoices their own way, so there is no single format to enforce.
# Spaces and lower case are keying slips, and they hide duplicates from exact matching.
raw = invoices["invoice_number"].fillna("")
untidy = raw != raw.str.strip().str.upper()
add("Invoice number untidy", int(untidy.sum()), "numbers with spaces or lower case")

# ---------- 11. Unit price far above the PO price ----------
if po_price is not None:
    slip = invoices["invoice_unit_price"] >= PRICE_LIMIT * po_price
    add("Price far above PO", int(slip.sum()), f"unit price {PRICE_LIMIT}x the PO price or more")
else:
    add("Price far above PO", 0, "no PO price to compare with", testable=False)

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
