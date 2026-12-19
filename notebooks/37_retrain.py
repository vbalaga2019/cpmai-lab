"""
Day 9: how much performance comes back if we retrain on half of next quarter? (synthetic data, practice only)

Learns from:  the 5,000 invoices v0.1 learned from, plus the EARLIER half of next quarter (split by date, whole POs)
Tested on:    the LATER half, which the new model never sees, and the original test set (has it forgotten anything?)
Same model type, same settings, same 0.10 threshold. The candidate is NOT saved: v0.1 stays the current model.
Then repeats the test on 20 random halves, so one lucky split cannot mislead us.
Run after 09_drift.py:
    python notebooks/37_retrain.py
"""
import importlib

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.tree import export_text

from ap_match import match_rules

drift = importlib.import_module("09_drift")                 # threshold, dollar values, next quarter's folder
fix = importlib.import_module("35_freight_fix")             # freight as its own field
setup = importlib.import_module("12_classifier")
FEATURES, TARGET = setup.FEATURES, setup.TARGET
evaluate = drift.evaluate
RANDOM_HALVES = 20


def held(model, df):
    return pd.Series(model.predict_proba(df[FEATURES])[:, 1] >= drift.THRESHOLD, index=df.index)


def row(name, real, flagged):
    c = evaluate.cells(real, flagged)
    cost = evaluate.yearly_cost(c, evaluate.cfg["annual_invoices"] / len(real))      # review and misses, not running cost
    return {"": name, "caught": f"{c['caught']} of {real.sum()}", "recall": f"{c['caught'] / real.sum():.1%}",
            "false alarms": f"{c['false_alarm']} of {(~real).sum()}", "held": f"{flagged.mean():.1%}", "cost a year": f"${cost:,.0f}"}


def smallest_gap_held(model, typical):
    """Take a typical clean invoice, raise only the price, and return the first gap (%) the model holds."""
    gaps = np.arange(0.1, 10.05, 0.1).round(1)
    trial = pd.DataFrame([typical] * len(gaps)).reset_index(drop=True)
    trial["price_variance_pct"] = gaps
    trial["price_variance_usd"] = gaps / 100 * typical["invoice_amount"]
    flagged = held(model, trial)
    return gaps[flagged.to_numpy().argmax()] if flagged.any() else None


def main():
    old = pd.concat([pd.read_csv(setup.PREPARED / f"{f}.csv") for f in ["train", "test"]], ignore_index=True)
    v01 = joblib.load(drift.ROOT / "models" / "classifier_v0.1.joblib")
    quarter = pd.read_csv(drift.OUT / "prepared.csv", parse_dates=["invoice_date"])
    invoices = pd.read_csv(drift.OUT / "invoices.csv", dtype={"invoice_number": str})
    separate = fix.separate_freight(quarter, invoices, pd.read_csv(drift.OUT / "purchase_orders.csv"))
    key = quarter[["invoice_id"]].merge(pd.read_csv(drift.OUT / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    quarter[TARGET] = (key["true_cause"] != "clean").astype(int)

    def retrain(learn):
        both = pd.concat([old, quarter[learn]], ignore_index=True)
        return clone(v01).fit(both[FEATURES], both[TARGET])          # same type and settings as v0.1

    # ---------- 1. The realistic split: learn from the earlier half, test on the later half ----------
    po_start = quarter.groupby("po_number")["invoice_date"].transform("min")
    # Invoices sorted by when their PO was first billed; the PO on the halfway line stays whole
    halfway = po_start.sort_values().iloc[len(quarter) // 2]
    learn = po_start < halfway
    test = ~learn
    assert not set(quarter.loc[learn, "po_number"]) & set(quarter.loc[test, "po_number"]), "A PO is in both halves"
    new = retrain(learn)
    later, real = quarter[test], quarter.loc[test, TARGET] == 1
    print(f"Learned from {len(old):,} + {learn.sum():,} invoices, tested on {test.sum():,} later ones ({real.sum()} real exceptions)\n")
    print("LATER HALF OF NEXT QUARTER (dollars are estimates, before any running cost)")
    results = {"v0.1, not retrained": held(v01, later), "Retrained": held(new, later), "Match rules": match_rules(later),
               "v0.1 + freight fix": held(v01, separate[test]), "Match rules + freight fix": match_rules(separate[test])}
    print(pd.DataFrame([row(n, real, f) for n, f in results.items()]).to_string(index=False))
    before = (~real & results["v0.1, not retrained"]).sum()
    after = (~real & results["Retrained"]).sum()
    print(f"False alarms removed by retraining: {before - after} of {before} ({(before - after) / before:.0%})")
    missed = later[real & ~results["Retrained"]].merge(key, on="invoice_id")
    print("Missed by the retrained model:", missed["true_cause"].value_counts().to_dict(),
          "price gaps:", missed.loc[missed["true_cause"] == "price_variance", "price_variance_pct"].round(1).tolist())

    # ---------- 2. Has it forgotten the old conditions? ----------
    base = pd.read_csv(drift.DATA / "new_batch" / "prepared.csv")
    base_real = base[TARGET] == 1
    print("\nORIGINAL TEST SET")
    print(pd.DataFrame([row(n, base_real, held(m, base)) for n, m in {"v0.1, not retrained": v01, "Retrained": new}.items()]).to_string(index=False))

    # ---------- 3. What did it learn to let through? ----------
    typical = old.loc[old[TARGET] == 0, FEATURES].median()
    print("\nSMALLEST PRICE GAP HELD on a typical clean invoice "
          f"(${typical['invoice_amount']:,.0f}): v0.1 {smallest_gap_held(v01, typical)}%, retrained {smallest_gap_held(new, typical)}%")
    print(export_text(new, feature_names=FEATURES, decimals=2, show_weights=True))

    # ---------- 4. Twenty random halves ----------
    rng = np.random.default_rng(drift.SEED)
    orders, rows = quarter["po_number"].unique(), []
    for _ in range(RANDOM_HALVES):
        learn = quarter["po_number"].isin(rng.choice(orders, len(orders) // 2, replace=False))
        m, part = retrain(learn), quarter[~learn]
        r, a, b = part[TARGET] == 1, held(v01, part), held(m, part)
        rows.append({"removed": 1 - (~r & b).sum() / (~r & a).sum(), "recall": (r & b).sum() / r.sum(),
                     "gap": smallest_gap_held(m, typical)})
    t = pd.DataFrame(rows)
    print(f"{RANDOM_HALVES} RANDOM HALVES: false alarms removed {t['removed'].min():.0%} to {t['removed'].max():.0%} (middle {t['removed'].median():.0%}); "
          f"recall {t['recall'].min():.1%} to {t['recall'].max():.1%} (middle {t['recall'].median():.1%}); "
          f"smallest gap held {t['gap'].min()}% to {t['gap'].max()}%")


if __name__ == "__main__":
    main()
