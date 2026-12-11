"""
Phase III: data preparation pipeline (synthetic data).

Reads the raw data, stops if it holds impossible values, builds one row per invoice with 10 features, splits the rows
80/20 into train and test in two ways, and saves both pairs to data/prepared/:
    train.csv, test.csv                   random split, for learning
    train_by_date.csv, test_by_date.csv   newest POs as the test, for any score a sponsor sees
Same raw data in, same files out: the random split uses a fixed seed.

Golden rule: every feature uses only what AP knew on the invoice date.
Run after 01_generate_data.py and 02_generate_holds.py:
    python notebooks/05_prepare.py
"""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

# ---------- Choices you can change ----------
SEED = 42                    # fixes the shuffle, so everyone gets the same split
TEST_SHARE = 0.20            # share of invoices held back for the final test
DUPLICATE_WINDOW_DAYS = 60   # how far back to look for the same bill (as in 03_rules_benchmark.py)
PRICE_LIMIT = 5              # a price this many times the PO price is a keying slip (as in 04_data_quality.py)
AMOUNT_TOLERANCE = 0.01      # amount may differ from quantity x price by 1%, for rounding

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = DATA / "prepared"

# Reference columns: for tracing a row back to the ERP, NOT for the model to learn from
REFERENCE = ["invoice_id", "po_number", "vendor_id", "invoice_date"]
FEATURES = ["price_variance_pct", "price_variance_usd", "quantity_variance", "days_po_to_invoice", "days_receipt_to_invoice",
            "vendor_size", "vendor_past_exception_rate", "vendor_past_invoice_count",
            "invoice_amount", "possible_duplicate"]
TARGET = "is_exception"      # the answer the model must learn to predict


def load_raw():
    """Read the raw files and join each invoice to its PO, vendor and true outcome."""
    invoices = pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
    orders = pd.read_csv(DATA / "purchase_orders.csv", parse_dates=["po_date"]).drop(columns="vendor_id")
    vendors = pd.read_csv(DATA / "vendors.csv")[["vendor_id", "vendor_size"]]
    answers = pd.read_csv(DATA / "answer_key.csv")     # used ONLY to build the target
    holds = pd.read_csv(DATA / "hold_history.csv", parse_dates=["hold_date"])
    receipts = pd.concat([pd.read_csv(DATA / name, parse_dates=["receipt_date"])
                          for name in ["goods_receipts.csv", "late_receipts.csv"]])

    # validate= stops the run if a PO, vendor or answer appears twice and would multiply rows
    df = (invoices.merge(orders, on="po_number", how="left", validate="many_to_one")
          .merge(vendors, on="vendor_id", how="left", validate="many_to_one")
          .merge(answers, on="invoice_id", how="left", validate="one_to_one")
          .sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True))
    if df.isna().any().any():
        raise ValueError("Raw data has blanks, or invoices with no PO, vendor or answer. Fix before preparing.")
    stop_on_bad_values(df)
    # Date each invoice first went on hold; blank if it never did
    df["hold_date"] = df["invoice_id"].map(holds.groupby("invoice_id")["hold_date"].min())
    if (df["hold_date"] < df["invoice_date"]).any():
        raise ValueError("Some holds are dated before their invoice. Fix before preparing.")
    df[TARGET] = (df["true_cause"] != "clean").astype(int)
    return df, receipts


def stop_on_bad_values(df):
    """Stop if any invoice holds a value that cannot be true. Fix these at the source, never here."""
    expected = df["invoice_quantity"] * df["invoice_unit_price"]
    problems = {
        "amount is zero or negative": df["invoice_amount"] <= 0,
        "invoice dated before its PO": df["invoice_date"] < df["po_date"],
        "invoice dated in the future": df["invoice_date"] > pd.Timestamp.today(),
        f"price {PRICE_LIMIT}x the PO price or more": df["invoice_unit_price"] >= PRICE_LIMIT * df["po_unit_price"],
        "amount is not quantity x price": (df["invoice_amount"] - expected).abs() > AMOUNT_TOLERANCE * expected.abs(),
    }
    found = [f"   {name}: {bad.sum()} (first: {df.loc[bad, 'invoice_id'].iloc[0]})"
             for name, bad in problems.items() if bad.any()]
    if found:
        raise SystemExit("STOP: fix these invoices at the source, then run again\n" + "\n".join(found))


def add_features(df, receipts):
    """Add the 10 features, one business question at a time."""
    # Receipts AP could see on the invoice date. Later ones are the future: using them is leakage
    seen = df[["invoice_id", "po_number", "invoice_date"]].merge(receipts, on="po_number")
    seen = seen[seen["receipt_date"] <= seen["invoice_date"]].groupby("invoice_id")
    received_to_date = df["invoice_id"].map(seen["received_quantity"].sum()).fillna(0)
    last_receipt = df["invoice_id"].map(seen["receipt_date"].max())
    billed_to_date = df.groupby("po_number")["invoice_quantity"].cumsum()

    # 1. PRICE VARIANCE %: is the supplier charging more than we agreed?
    #    +5 means 5% above the PO price, negative means below. Over 2% breaks the AP tolerance.
    df["price_variance_pct"] = ((df["invoice_unit_price"] / df["po_unit_price"] - 1) * 100).round(4)

    #    Same gap IN DOLLARS: what does it cost us? Price difference x quantity. AP uses it to work the
    #    biggest overcharges first: 5% over can be $2, and 1% over can be $2,000.
    df["price_variance_usd"] = ((df["invoice_unit_price"] - df["po_unit_price"]) * df["invoice_quantity"]).round(2)

    # 2. QUANTITY VARIANCE: are we being billed for goods we have not received?
    #    Units invoiced minus units received, as running totals on the PO, because one PO can have
    #    several invoices and deliveries. 12 means 12 units billed but not received yet.
    df["quantity_variance"] = (billed_to_date - received_to_date).astype(int)

    # 3. DAYS FROM PO TO INVOICE: how long after ordering did the bill arrive?
    #    Very early can mean billing before delivery. Very late can mean a part-delivery or a resent bill.
    df["days_po_to_invoice"] = (df["invoice_date"] - df["po_date"]).dt.days

    # 4. DAYS FROM RECEIPT TO INVOICE: how long after the latest delivery did the bill arrive?
    #    BLANK means nothing had been received yet. That is a warning in itself, so we do not
    #    fill it with 0, which would wrongly say "delivered and billed on the same day".
    df["days_receipt_to_invoice"] = (df["invoice_date"] - last_receipt).dt.days.astype("Int64")

    # 5. VENDOR SIZE: 1 = Small, 2 = Medium, 3 = Large.
    #    Small suppliers often bill by hand. Fairness watch: check who gets flagged, by size.
    df["vendor_size"] = df["vendor_size"].map({"Small": 1, "Medium": 2, "Large": 3})

    # 6. VENDOR'S PAST EXCEPTION RATE: does this supplier often cause trouble?
    #    Share of the supplier's EARLIER invoices that had gone on hold by now (0.15 = 15%).
    #    "By now" means the HOLD date is before this invoice date. A January invoice held in
    #    February must not count against the supplier in January: nobody knew yet.
    #    It uses holds, which AP can see, not the answer key. Same-day invoices and holds are left out.
    #    BLANK means no history yet, which is not the same as a perfect record.
    #
    # 7. VENDOR'S PAST INVOICE COUNT: how much should we trust that rate?
    #    Number of earlier invoices behind it. A 100% rate on 1 invoice is weak evidence;
    #    on 50 invoices it would be strong. 0 means a new supplier.
    def count_before(column):
        """For each invoice, count the supplier's dates in this column that fall before its invoice date."""
        counts = pd.Series(0, index=df.index)
        for _, rows in df.groupby("vendor_id"):
            dates = rows[column].dropna().sort_values()
            counts[rows.index] = dates.searchsorted(rows["invoice_date"], side="left")   # left = strictly before
        return counts

    df["vendor_past_invoice_count"] = count_before("invoice_date")
    past_holds = count_before("hold_date")
    # Dividing 0 by 0 gives a blank, which is what we want for a new supplier
    df["vendor_past_exception_rate"] = (past_holds / df["vendor_past_invoice_count"]).round(4)

    # 8. INVOICE AMOUNT: how much money is at stake? Already in the raw data, in dollars.

    # 9. POSSIBLE DUPLICATE: are we about to pay the same bill twice? 1 = yes, 0 = no.
    #    Flag if EITHER test is true:
    #    a) Same supplier and amount within 60 days AND the PO is now billed beyond what was ordered.
    #       The PO test matters: equal part-deliveries repeat the amount but never exceed the order.
    #    b) Same supplier and same digits in the invoice number: "INV-65829" is a copy of "65829".
    last_same = df.groupby(["vendor_id", "invoice_amount"])["invoice_date"].shift()
    seen_recently = (df["invoice_date"] - last_same).dt.days <= DUPLICATE_WINDOW_DAYS
    same_amount = seen_recently & (billed_to_date > df["po_quantity"])
    digits = df["invoice_number"].str.replace(r"\D", "", regex=True).str.lstrip("0")
    same_number = df.assign(digits=digits).duplicated(["vendor_id", "digits"]) & (digits != "")
    df["possible_duplicate"] = (same_amount | same_number).astype(int)

    return df[REFERENCE + FEATURES + [TARGET]]


def check(prepared, expected_rows):
    """Stop rather than save a bad file."""
    may_be_blank = ["days_receipt_to_invoice", "vendor_past_exception_rate"]
    assert len(prepared) == expected_rows and prepared["invoice_id"].is_unique, "Not one row per invoice"
    assert prepared.drop(columns=may_be_blank).notna().all().all(), "Unexpected blank values"
    assert (prepared["vendor_past_exception_rate"].isna() == (prepared["vendor_past_invoice_count"] == 0)).all(), \
        "The past rate should be blank only for suppliers with no history"
    assert (prepared["days_receipt_to_invoice"].dropna() >= 0).all(), "A future receipt leaked in"


def split_by_date(prepared):
    """Learn from the past, test on the future, as in live use. Returns train, test, start date."""
    # Date each PO by its first invoice, so all invoices on a PO stay together
    po_start = prepared.groupby("po_number")["invoice_date"].transform("min")
    test_start = po_start.quantile(1 - TEST_SHARE, interpolation="higher")
    test = prepared[po_start >= test_start]
    # Older POs can still be billed after the test starts. Those invoices go in neither file:
    # in train they would teach the model from the future, in test they would split a PO
    train = prepared[(po_start < test_start) & (prepared["invoice_date"] < test_start)]

    assert train["invoice_date"].max() < test["invoice_date"].min(), "Train overlaps the test period"
    assert not test["po_number"].isin(train["po_number"]).any(), "A PO is in both train and test"
    return train, test, test_start


def save(parts):
    """Save each part and print its size and exception rate."""
    OUT.mkdir(exist_ok=True)
    for name, part in parts.items():
        part.sort_values("invoice_id").to_csv(OUT / f"{name}.csv", index=False)
        print(f"   {name}: {len(part):,} invoices, {part[TARGET].mean():.1%} exceptions")


def main():
    raw, receipts = load_raw()
    prepared = add_features(raw, receipts)
    check(prepared, len(raw))

    # Split 1, random. Invoices from one PO, or from later dates, can land on either side
    print("Random split")
    train, test = train_test_split(prepared, test_size=TEST_SHARE, random_state=SEED)
    save({"train": train, "test": test})
    shared = test["po_number"].isin(train["po_number"])
    print(f"   Test invoices whose PO also appears in train: {shared.sum()} of {len(test):,} ({shared.mean():.0%})")

    # Split 2, by date
    train, test, test_start = split_by_date(prepared)
    print(f"\nDate split, test starts {test_start:%Y-%m-%d}")
    save({"train_by_date": train, "test_by_date": test})
    print(f"   Left out (older PO, billed after the test starts): {len(prepared) - len(train) - len(test)}")

    blanks = prepared[FEATURES].isna().sum()
    print("\nBlank on purpose:")
    print(blanks[blanks > 0].to_string())


if __name__ == "__main__":
    main()
