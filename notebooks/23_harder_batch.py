"""
Track 3, Phase II: how many harder problems do today's match rules miss? (synthetic data, practice only)

Takes a COPY of the new batch, adds 100 invoices of each of four harder problems, and runs the unchanged rules:
    A  disguised duplicate   the same bill resent with a different invoice number
    B  wrong PO              booked against another order from the same supplier
    C  freight or unit error freight hidden in the price, or billed in the wrong unit
    D  steady overcharge     1.0% to 1.9% over, every time, from the same few suppliers
The invoices to change are picked at random, not picked because the rules would miss them.
Saves the batch to data/harder_batch/. Nothing in data/new_batch/ changes.
    python notebooks/23_harder_batch.py
"""
from pathlib import Path
import importlib

import numpy as np
import pandas as pd

from ap_match import PRICE_TOLERANCE, match_rules

# ---------- Choices fixed before the run. These are guesses, not measured rates ----------
SEED = 7
EACH = 100                        # invoices of each problem type
RESENT_AFTER = (5, 45)            # days until a duplicate is resent
OTHER_PO_WINDOW = 180             # a wrong PO is another order from the last 180 days
FREIGHT_ADDS = (0.02, 0.08)       # freight adds 2% to 8% to the price (as in 14_messy_invoices.py)
BOX_SIZE = 10                     # units in a box (same source)
STEADY_SUPPLIERS = 5              # suppliers that overcharge, 20 invoices each
STEADY_RATE = (0.010, 0.019)      # each keeps one rate, always under the 2% tolerance
NAMES = {"disguised_duplicate": "A disguised duplicate", "wrong_po": "B wrong PO",
         "freight_or_unit": "C freight or unit error", "steady_overcharge": "D steady overcharge"}

OUT = Path(__file__).resolve().parent.parent / "data" / "harder_batch"
prepare = importlib.import_module("05_prepare")
load_batch = importlib.import_module("14_messy_invoices").load_batch
PO_COLUMNS = ["po_number", "po_date", "po_quantity", "po_unit_price"]


def disguise(number, rng):
    """Half get one digit changed (a typo), half get a revision number such as -2."""
    if rng.random() < 0.5:
        return number + "-2"
    last = int(number[-1])
    return number[:-1] + str((last + rng.integers(1, 10)) % 10)


def add_problems(df, rng, each=EACH, steady=True):
    """Change or copy clean invoices. Each invoice gets at most one problem.
    each: invoices of each problem type. steady=False skips D, for a batch that adds its own
    overcharging suppliers first (27_day8_batches.py). The defaults give exactly the Day 7 batch."""
    EACH = each                   # the rest of this function reads EACH
    df = df.copy()
    df["overpaid"] = 0.0          # dollars lost if the invoice is simply paid
    df["detail"] = ""

    def pick(count, rows=None):
        """Random clean invoices that have no problem yet."""
        free = df[df["true_cause"] == "clean"] if rows is None else rows
        return rng.choice(free.index, count, replace=False)

    # D first, because it needs suppliers with enough invoices. Price of $5 or more, so cents do not distort the rate
    if steady:
        per_supplier = EACH // STEADY_SUPPLIERS
        able = df[(df["true_cause"] == "clean") & (df["po_unit_price"] >= 5)]
        counts = able["vendor_id"].value_counts()
        suppliers = rng.choice(sorted(counts[counts >= per_supplier].index), STEADY_SUPPLIERS, replace=False)
        for supplier in suppliers:
            rows = pick(per_supplier, able[able["vendor_id"] == supplier])
            df.loc[rows, "invoice_unit_price"] = (df.loc[rows, "po_unit_price"] * (1 + rng.uniform(*STEADY_RATE))).round(2)
            df.loc[rows, "true_cause"] = "steady_overcharge"

    # C: 50 with freight, 25 billed per box, 25 billed per unit when the order was per box
    rows = pick(EACH // 2)
    df.loc[rows, "invoice_unit_price"] = (df.loc[rows, "po_unit_price"]
                                          * (1 + rng.uniform(*FREIGHT_ADDS, len(rows)))).round(2)
    df.loc[rows, ["true_cause", "detail"]] = ["freight_or_unit", "freight"]
    whole_boxes = df[(df["true_cause"] == "clean") & (df["invoice_quantity"] % BOX_SIZE == 0)]
    rows = pick(EACH // 4, whole_boxes)
    df.loc[rows, "invoice_unit_price"] *= BOX_SIZE
    df.loc[rows, "invoice_quantity"] //= BOX_SIZE
    df.loc[rows, ["true_cause", "detail"]] = ["freight_or_unit", "per box"]
    rows = pick(EACH // 4)
    df.loc[rows, "invoice_unit_price"] = (df.loc[rows, "invoice_unit_price"] / BOX_SIZE).round(4)
    df.loc[rows, "invoice_quantity"] *= BOX_SIZE
    df.loc[rows, ["true_cause", "detail"]] = ["freight_or_unit", "per unit"]

    # B: move the invoice to another recent order from the same supplier
    orders = df.drop_duplicates("po_number")[["vendor_id"] + PO_COLUMNS]
    moved = 0
    for row in pick(int((df["true_cause"] == "clean").sum())):      # random order, stop at 100
        bill = df.loc[row]
        age = (bill["invoice_date"] - orders["po_date"]).dt.days
        others = orders[(orders["vendor_id"] == bill["vendor_id"]) & (orders["po_number"] != bill["po_number"])
                        & age.between(0, OTHER_PO_WINDOW)]
        if len(others):
            df.loc[row, PO_COLUMNS] = others.loc[rng.choice(others.index), PO_COLUMNS]
            df.loc[row, "true_cause"] = "wrong_po"
            moved += 1
        if moved == EACH:
            break

    # A: resend a clean bill under a different number
    copies = df.loc[pick(EACH)].copy()
    copies["invoice_number"] = [disguise(n, rng) for n in copies["invoice_number"]]
    copies["invoice_date"] += pd.to_timedelta(rng.integers(RESENT_AFTER[0], RESENT_AFTER[1] + 1, EACH), unit="D")
    copies["invoice_id"] = [f"H{n:05d}" for n in range(1, EACH + 1)]
    copies["true_cause"] = "disguised_duplicate"
    df = pd.concat([df, copies], ignore_index=True)

    df["invoice_amount"] = (df["invoice_quantity"] * df["invoice_unit_price"]).round(2)
    over = ((df["invoice_unit_price"] - df["po_unit_price"]) * df["invoice_quantity"]).round(2)
    priced_over = (df["true_cause"] == "steady_overcharge") | (df["detail"] == "freight")
    df.loc[priced_over, "overpaid"] = over[priced_over]
    df.loc[df["true_cause"] == "disguised_duplicate", "overpaid"] = df["invoice_amount"]
    df[prepare.TARGET] = (df["true_cause"] != "clean").astype(int)
    return df.sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True)


def main():
    before, receipts = load_batch()
    df = add_problems(before, np.random.default_rng(SEED))
    ready = prepare.add_features(df.copy(), receipts).merge(
        df[["invoice_id", "true_cause", "detail", "overpaid"]], on="invoice_id", validate="one_to_one")
    ready["held"] = match_rules(ready)
    # Which check fired? More than one can
    ready["price"] = ready["price_variance_pct"] > PRICE_TOLERANCE * 100
    ready["quantity"] = ready["quantity_variance"] > 0
    ready["duplicate"] = ready["possible_duplicate"] == 1

    print(f"{len(ready):,} invoices: the new batch plus {EACH} of each harder problem\n")
    print("Problem                    made  missed   price check  quantity check  duplicate check   overpaid if missed")
    for cause, name in NAMES.items():
        rows = ready[ready["true_cause"] == cause]
        missed = rows[~rows["held"]]
        assert len(rows) == EACH, f"Expected {EACH} of {cause}"
        print(f"{name:<25} {len(rows):>5} {len(missed):>7} {rows['price'].sum():>13} {rows['quantity'].sum():>15}"
              f" {rows['duplicate'].sum():>16}   ${missed['overpaid'].sum():>10,.0f}  (median ${missed['overpaid'].median():,.0f})")
    hard = ready[ready["true_cause"].isin(NAMES)]
    print(f"{'All four':<25} {len(hard):>5} {(~hard['held']).sum():>7}")

    detail = ready[ready["true_cause"] == "freight_or_unit"].groupby("detail")["held"].agg(["size", "sum"])
    print("\nInside C (made, held):", {k: tuple(int(x) for x in v) for k, v in detail.iterrows()})
    old = ready[ready["is_exception"].eq(1) & ~ready["true_cause"].isin(NAMES)]
    clean = ready[ready["true_cause"] == "clean"]
    print(f"Original problems: {len(old)} made, {(~old['held']).sum()} missed")
    print(f"Good invoices held by mistake: {clean['held'].sum()} of {len(clean):,} (1 before the harder problems were added)")

    OUT.mkdir(exist_ok=True)
    df[["invoice_id", "invoice_number", "vendor_id", "po_number", "invoice_date", "invoice_quantity",
        "invoice_unit_price", "invoice_amount"]].to_csv(OUT / "invoices.csv", index=False)
    df[["invoice_id", "true_cause", "detail", "overpaid"]].to_csv(OUT / "answer_key.csv", index=False)
    ready[prepare.REFERENCE + prepare.FEATURES + [prepare.TARGET]].to_csv(OUT / "prepared.csv", index=False)
    print(f"\nSaved to {OUT.relative_to(OUT.parent.parent)}. Orders and receipts are unchanged: use data/new_batch/")


if __name__ == "__main__":
    main()
