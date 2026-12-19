"""
Day 9: does sending freight as its own field fix the drift problem? (synthetic data, practice only)

09_drift.py showed the model holding 221 good invoices, because the extract folded freight into the unit price.
This rescores the SAME 2,000 invoices with the SAME model and threshold. One thing changes: the price gap compares
the goods price on the bill with the PO, and freight is left out. Nothing is retrained and no file is changed.
Run after 09_drift.py:
    python notebooks/35_freight_fix.py
"""
import importlib

import joblib
import pandas as pd

from ap_match import match_rules

drift = importlib.import_module("09_drift")      # same threshold, same scoring, same dollar values


def separate_freight(prepared, invoices, orders):
    """Recompute the two price facts from the goods price only. Every other fact stays as it was."""
    fixed = prepared.copy()
    bill = (prepared[["invoice_id", "po_number"]]
            .merge(invoices[["invoice_id", "invoice_quantity", "invoice_unit_price"]], on="invoice_id", validate="one_to_one")
            .merge(orders[["po_number", "po_unit_price"]], on="po_number", validate="many_to_one"))
    assert (bill["invoice_id"] == fixed["invoice_id"]).all(), "Rows moved in the join"
    fixed["price_variance_pct"] = ((bill["invoice_unit_price"] / bill["po_unit_price"] - 1) * 100).round(4)
    fixed["price_variance_usd"] = ((bill["invoice_unit_price"] - bill["po_unit_price"]) * bill["invoice_quantity"]).round(2)
    return fixed


def main():
    before = pd.read_csv(drift.OUT / "prepared.csv")
    invoices = pd.read_csv(drift.OUT / "invoices.csv", dtype={"invoice_number": str})
    after = separate_freight(before, invoices, pd.read_csv(drift.OUT / "purchase_orders.csv"))
    no_freight = (invoices.set_index("invoice_id")["freight_amount"].reindex(before["invoice_id"]) == 0).to_numpy()
    assert before[no_freight].equals(after[no_freight]), "An invoice without freight changed"

    # The unchanged model decides before the answer key is read
    model = joblib.load(drift.ROOT / "models" / "classifier_v0.1.joblib")
    versions = {"Freight in the price": before, "Freight separate": after}
    held = {name: pd.Series(model.predict_proba(df[drift.FEATURES])[:, 1] >= drift.THRESHOLD)
            for name, df in versions.items()}

    key = before[["invoice_id"]].merge(pd.read_csv(drift.OUT / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    real = key["true_cause"] != "clean"
    print(f"NEXT QUARTER, {len(before):,} invoices, classifier v0.1 at {drift.THRESHOLD:.2f} (dollars are estimates)")
    print(pd.DataFrame({name: drift.score(real, held[name], match_rules(df)) for name, df in versions.items()}).to_string())

    print("\nMISTAKES (missed, false alarms)")
    for name, df in versions.items():
        rules = match_rules(df)
        print(f"   {name:<22} model {(real & ~held[name]).sum()}, {(~real & held[name]).sum():<4}"
              f" match rules {(real & ~rules).sum()}, {(~real & rules).sum()}")
    missed = real & ~held["Freight separate"]
    print("\nStill missed by the model:", key[missed].merge(invoices[["invoice_id", "invoice_amount"]]).to_dict("records"))


if __name__ == "__main__":
    main()
