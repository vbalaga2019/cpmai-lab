"""
Phase IV: what happens to the rules and the models when invoices get messy? (synthetic data)

Adds four kinds of real-world mess to a COPY of the new batch, in memory, then scores the match rules,
the decision tree (classifier v0.1) and logistic regression. Nothing is retrained on the mess.
The mess never changes the truth: a clean invoice with freight in its price is still a clean invoice.
Run after 12_classifier.py:
    python notebooks/14_messy_invoices.py
"""
from pathlib import Path
import importlib

import joblib
import numpy as np
import pandas as pd

# ---------- Choices fixed before the run. These are guesses, not measured rates ----------
SEED = 42
FREIGHT_SHARE = 0.04          # invoices with freight buried in the unit price
FREIGHT_ADDS = (0.02, 0.08)   # it adds 2% to 8% to the price
BOX_SHARE = 0.02              # billed per box, ordered per unit
BOX_SIZE = 10
NO_PO_SHARE = 0.05            # the supplier left the PO number off
LATE_RECEIPT_SHARE = 0.05     # receipts posted late by our own warehouse
LATE_DAYS = (3, 14)
MESS_LEVELS = {"No mess": 0, "Half the mess": 0.5, "Planned mess": 1, "Double the mess": 2}

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "data" / "new_batch"
prepare = importlib.import_module("05_prepare")
classifier = importlib.import_module("12_classifier")
FEATURES, TARGET = classifier.FEATURES, classifier.TARGET


def load_batch():
    """Join each new invoice to its PO and true cause, in date order."""
    df = (pd.read_csv(BATCH / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
          .merge(pd.read_csv(BATCH / "purchase_orders.csv", parse_dates=["po_date"]).drop(columns="vendor_id"),
                 on="po_number", validate="many_to_one")
          .merge(pd.read_csv(BATCH / "answer_key.csv"), on="invoice_id", validate="one_to_one")
          .sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True))
    df[TARGET] = (df["true_cause"] != "clean").astype(int)
    # The pipeline expects these two, but none of the three contenders uses them
    df["vendor_size"], df["hold_date"] = "Small", pd.NaT
    receipts = pd.concat([pd.read_csv(BATCH / f, parse_dates=["receipt_date"])
                          for f in ["goods_receipts.csv", "late_receipts.csv"]], ignore_index=True)
    return df, receipts


def add_mess(df, receipts, level):
    """Return messy copies. Each invoice gets at most one kind of invoice mess."""
    df, receipts = df.copy(), receipts.copy()
    rng = np.random.default_rng(SEED)
    draw = rng.random(len(df))
    freight, box, no_po = level * FREIGHT_SHARE, level * BOX_SHARE, level * NO_PO_SHARE
    df["mess"] = np.select([draw < freight, draw < freight + box, draw < freight + box + no_po],
                           ["freight in price", "billed per box", "no PO"], default="none")
    df["extra"] = rng.uniform(*FREIGHT_ADDS, len(df))
    # A resent bill is a copy, so it carries the same mess as its original
    same_bill = ["po_number", "invoice_quantity", "invoice_unit_price"]
    copies = df["true_cause"] == "duplicate"
    for column in ["mess", "extra"]:
        df.loc[copies, column] = df.groupby(same_bill)[column].transform("first")[copies]
    # Only whole boxes can be billed per box
    df.loc[(df["mess"] == "billed per box") & (df["invoice_quantity"] % BOX_SIZE != 0), "mess"] = "none"

    is_freight, is_box, is_no_po = (df["mess"] == m for m in ["freight in price", "billed per box", "no PO"])
    df["invoice_unit_price"] = df["invoice_unit_price"].where(
        ~is_freight, (df["invoice_unit_price"] * (1 + df["extra"])).round(2))
    df["invoice_unit_price"] = df["invoice_unit_price"].where(~is_box, df["invoice_unit_price"] * BOX_SIZE)
    df["invoice_quantity"] = df["invoice_quantity"].where(~is_box, df["invoice_quantity"] // BOX_SIZE)
    df["invoice_amount"] = (df["invoice_quantity"] * df["invoice_unit_price"]).round(2)
    df.loc[is_no_po, "po_number"] = "NO PO " + df["invoice_id"]      # not linked to any order
    df.loc[is_no_po, ["po_unit_price", "po_quantity", "po_date"]] = None

    late = rng.random(len(receipts)) < level * LATE_RECEIPT_SHARE
    days = pd.to_timedelta(rng.integers(LATE_DAYS[0], LATE_DAYS[1] + 1, len(receipts)), unit="D")
    receipts["receipt_date"] = receipts["receipt_date"].where(~late, receipts["receipt_date"] + days)
    return df, receipts


def build_features(df, receipts):
    """Use the same pipeline as before. With no PO, there is nothing to compare, so those facts are blank."""
    ready = prepare.add_features(df.copy(), receipts).merge(df[["invoice_id", "true_cause", "mess"]], on="invoice_id")
    needs_po = ["price_variance_pct", "price_variance_usd", "quantity_variance",
                "days_po_to_invoice", "days_receipt_to_invoice"]
    ready[needs_po] = ready[needs_po].astype(float)
    ready.loc[ready["mess"] == "no PO", needs_po] = np.nan
    return ready


def main():
    # Both models learned from the original, tidy invoices
    old = pd.concat([pd.read_csv(classifier.PREPARED / f) for f in ["train.csv", "test.csv"]])
    models = {"Decision tree": joblib.load(ROOT / "models" / "classifier_v0.1.joblib"),
              "Scorecard": classifier.MODELS["Logistic regression"].fit(old[FEATURES], old[TARGET])}
    df, receipts = load_batch()

    for level_name, level in MESS_LEVELS.items():
        ready = build_features(*add_mess(df, receipts, level))
        real = ready[TARGET] == 1
        flags = {"Rules, before": classifier.match_rules(ready, hold_if_no_po=False),   # no PO slips through
                 "Match rules": classifier.match_rules(ready)}                         # no PO goes to a person
        flags.update({name: pd.Series(model.predict(ready[FEATURES]) == 1) for name, model in models.items()})
        print(f"\n{level_name.upper()}: {real.sum()} exceptions, {(~real).sum():,} clean")
        for name, flagged in flags.items():
            missed, false_alarms = classifier.count_mistakes(real, flagged)
            print(f"   {name:<14} missed {missed:>3}, false alarms {false_alarms:>3}, "
                  f"holds that are real {real[flagged].mean():.0%}")
        if level == 1:
            # "none" = no mess on the invoice itself: late receipts, or a knock-on from another bill on the PO
            causes = {f"{name}, {what}": ready.loc[rows, "mess"].value_counts()
                      for name, flagged in flags.items()
                      for what, rows in {"false alarms": ~real & flagged, "missed": real & ~flagged}.items()}
            print("\n   Where the mistakes come from, by mess on the invoice:")
            print(pd.DataFrame(causes).T.fillna(0).astype(int).to_string())
            print("\n   Invoices with each mess:", ready["mess"].value_counts().to_dict(),
                  "\n   Missed by the rules, before:", ready.loc[real & ~flags["Rules, before"], "true_cause"].value_counts().to_dict(),
                  "\n   Rules, before, and tree disagree on:", (flags["Rules, before"] != flags["Decision tree"]).sum())
            silent = real & ~flags["Rules, before"] & (ready["mess"] == "no PO")
            print(f"   Exceptions with no PO that the rules let through, before: {silent.sum()}, "
                  f"worth ${ready.loc[silent, 'invoice_amount'].sum():,.0f}")


if __name__ == "__main__":
    main()
