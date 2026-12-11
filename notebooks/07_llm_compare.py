"""
Phase IV: describe 50 test invoices in plain words, to paste into an LLM chat (synthetic data).

Picks 50 invoices at random from data/prepared/test.csv, the same test file 06_model_v01.py is scored on,
and prints them in batches of 10. Same 50 every run.
The answer key is never opened, so nothing printed here can give the answer away.
    python notebooks/07_llm_compare.py
"""
from pathlib import Path
import importlib

import pandas as pd

# ---------- Choices fixed before the run ----------
SEED = 42            # same 50 invoices every time
HOW_MANY = 50
BATCH_SIZE = 10

DATA = Path(__file__).resolve().parent.parent / "data"

# Same wording as the Day 5 LLM test. It uses only what AP knew on the invoice date
describe = importlib.import_module("13_llm_comparison").describe


def load_facts():
    """Read the raw files and join each invoice to its PO and vendor name."""
    invoices = (pd.read_csv(DATA / "invoices.csv", dtype={"invoice_number": str})
                .merge(pd.read_csv(DATA / "purchase_orders.csv").drop(columns="vendor_id"), on="po_number")
                .merge(pd.read_csv(DATA / "vendors.csv")[["vendor_id", "vendor_name"]], on="vendor_id"))
    receipts = pd.concat([pd.read_csv(DATA / f) for f in ["goods_receipts.csv", "late_receipts.csv"]])
    return invoices, receipts


def main():
    invoices, receipts = load_facts()

    # Read only the invoice IDs from the test file. Its last column is the answer, so we leave it behind
    test_ids = pd.read_csv(DATA / "prepared" / "test.csv", usecols=["invoice_id"])["invoice_id"]
    picked = test_ids.sample(HOW_MANY, random_state=SEED)
    by_id = invoices.set_index("invoice_id", drop=False)

    for number, invoice_id in enumerate(picked, start=1):
        if number % BATCH_SIZE == 1:       # first invoice of a new batch
            print(f"\n========== BATCH {number // BATCH_SIZE + 1} of {HOW_MANY // BATCH_SIZE} ==========")
        invoice = by_id.loc[invoice_id]
        print(f"\nCase {number} ({invoice_id})")
        print(f"Vendor: {invoice['vendor_name']}, {invoice['vendor_id']}")
        print(describe(invoice, invoices, receipts))


if __name__ == "__main__":
    main()
