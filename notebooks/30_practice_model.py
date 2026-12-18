"""
Track 3, Day 8: the practice model, built on the TRAINING batch only (synthetic data, practice only).

The question is the same one the report answers: after each bill, should this supplier be listed for review?
The model must beat the fixed report (Window 20: 5+ suspicious bills and 20%+ of the last 20 bills).

How it works, in plain terms:
  1. After every bill, take a snapshot of the supplier's recent billing: four numbers AP could see.
  2. Label the snapshot "yes" if the supplier is overcharging AND the overcharging has started by then.
  3. A logistic regression (a simple, explainable scoring formula) learns to turn the four numbers into a score.
  4. A supplier is listed the first time its score reaches a cutoff.

Honesty rules, fixed before the run:
  - Every supplier is scored by a model that never saw it: 5 folds, split by supplier (cross-validation).
  - Supplier size is NOT a feature, so the model cannot learn "large means honest" or the reverse.
  - Cutoff rule, same as script 29: among cutoffs that wrongly list 3% or fewer of honest suppliers,
    pick the one that finds the most overcharging suppliers; on a tie, less overcharge paid before listing.
  - The sealed batch (data/day8_sealed/) is not opened. The final model and its cutoff are saved for Day 9.
This is a development result: the cutoff is chosen on the training batch, so only the sealed batch can confirm it.
    python notebooks/30_practice_model.py
"""
import importlib
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ap_match import match_rules

base = importlib.import_module("28_share_report_test")      # same batch, same scoring, same targets
window = importlib.import_module("29_window_test")          # the fixed report to beat

# ---------- Choices fixed before the run ----------
RECENT = 20                                   # look at each supplier's last 20 bills, like the fixed report
FEATURES = ["suspicious_recent", "share_recent", "avg_gap_recent", "bills_so_far"]
CUTOFFS = np.round(np.arange(0.05, 1.00, 0.05), 2)   # candidate score cutoffs, as first fixed
# CHANGE approved by the sponsor on 2026-12-17, after the first run and recorded before the second:
# the first run found no cutoff up to 0.95 with 3% or fewer honest suppliers listed. Balanced weighting
# pushes scores up, so the useful range lies above 0.95; the range was set wrongly, the rule is unchanged.
CUTOFFS = np.append(CUTOFFS, [0.96, 0.97, 0.98, 0.99])
FOLDS, SEED = 5, 8
MODEL_FILE = base.ROOT / "models" / "supplier_model_day8.joblib"


def snapshots(bills):
    """One row per bill: what AP would know about the supplier right after it. No answer key."""
    bills = bills.sort_values(["invoice_date", "invoice_id"]).copy()
    bills["suspicious"] = ~bills["held"] & (bills["price_variance_pct"] >= base.COUNT_FROM)
    # price gap of bills the rules let through; held bills count as 0 so big errors don't swamp the average
    bills["passed_gap"] = bills["price_variance_pct"].where(~bills["held"], 0).fillna(0)
    by = bills.groupby("vendor_id")
    bills["bills_so_far"] = by.cumcount() + 1
    size = bills["bills_so_far"].clip(upper=RECENT)
    bills["suspicious_recent"] = by["suspicious"].transform(lambda s: s.rolling(RECENT, min_periods=1).sum())
    bills["share_recent"] = bills["suspicious_recent"] / size
    bills["avg_gap_recent"] = by["passed_gap"].transform(lambda s: s.rolling(RECENT, min_periods=1).mean())
    return bills


def first_listing(snaps, scores, cutoff):
    """Listing date per supplier: the first bill where its score reaches the cutoff."""
    hit = snaps[scores >= cutoff]
    return hit.groupby("vendor_id")["invoice_date"].min()


def new_model():
    return make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))


def main():
    prepared = pd.read_csv(base.BATCH / "prepared.csv", parse_dates=["invoice_date"])
    prepared["held"] = match_rules(prepared)
    snaps = snapshots(prepared)

    # Labels for training: overcharging supplier, after its planned start
    suppliers = pd.read_csv(base.BATCH / "suppliers_key.csv", parse_dates=["planned_start"])
    start = snaps["vendor_id"].map(suppliers.set_index("vendor_id")["planned_start"])
    snaps["label"] = (snaps["invoice_date"] >= start).astype(int)      # NaT (honest) compares False

    # Out-of-fold scores: each supplier is scored by a model trained without it
    oof = pd.Series(np.nan, index=snaps.index)
    for train, test in GroupKFold(n_splits=FOLDS).split(snaps, snaps["label"], groups=snaps["vendor_id"]):
        m = new_model().fit(snaps.iloc[train][FEATURES], snaps.iloc[train]["label"])
        oof.iloc[test] = m.predict_proba(snaps.iloc[test][FEATURES])[:, 1]

    # Scoring against the answer key, same function as the report tests
    bills = prepared.merge(pd.read_csv(base.BATCH / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    suppliers = pd.read_csv(base.BATCH / "suppliers_key.csv")
    sizes = pd.read_csv(base.BATCH / "vendors.csv").set_index("vendor_id")["vendor_size"]

    def row(name, listed_at):
        r = base.score(listed_at, bills, suppliers, sizes)
        return {"version": name, "found": r["found"], "partway found": f"{r['found_partway']} of {r['partway']}",
                "paid before listing": r["gone"] / r["overpaid"], "honest listed": r["honest_listed"],
                "honest %": r["honest_listed"] / r["honest"], "large honest": r["by_size"]["Large"],
                "small honest": r["by_size"]["Small"]}

    sweep = pd.DataFrame([row(f"Model, cutoff {c:.2f}", first_listing(snaps, oof, c)) | {"cutoff": c}
                          for c in CUTOFFS]).set_index("version")

    fmt = {"paid before listing": "{:.1%}".format, "honest %": "{:.1%}".format}
    print(f"{len(bills):,} invoices, {len(suppliers)} overcharging suppliers, {sizes.size - len(suppliers)} honest")
    print(f"{len(snaps):,} snapshots for training, {snaps['label'].sum():,} labelled 'overcharging has started'\n")
    print("All cutoffs tried (scores out-of-fold):")
    print(sweep.drop(columns="cutoff").to_string(formatters=fmt) + "\n")

    # The cutoff rule, as written above
    eligible = sweep[sweep["honest %"] <= base.TARGETS["honest"]]
    if eligible.empty:
        print("No cutoff keeps honest listings at 3% or less: no model version is chosen")
        return
    chosen = eligible.sort_values(["found", "paid before listing"], ascending=[False, True]).index[0]
    cutoff = float(sweep.loc[chosen, "cutoff"])

    report = row("Fixed report (Window 20)", window.window_listing(prepared, RECENT))
    table = pd.DataFrame([report, sweep.loc[chosen].drop("cutoff").to_dict() | {"version": chosen}]).set_index("version")
    print("Report against the chosen model:")
    print(table.to_string(formatters=fmt))

    c = table.loc[chosen]
    print(f"\nChosen by the rule: cutoff {cutoff:.2f}")
    print(f"   targets: found all {'met' if c['found'] == len(suppliers) else 'missed'}, "
          f"24% or less paid {'met' if c['paid before listing'] <= base.TARGETS['gone'] else 'missed'}, "
          f"3% or less honest {'met' if c['honest %'] <= base.TARGETS['honest'] else 'missed'}")
    beats = (c["found"] >= report["found"] and c["paid before listing"] <= report["paid before listing"]
             and c["honest listed"] <= report["honest listed"])
    print(f"   at least as good as the report on all three: {beats}")

    # Final model on the whole training batch, saved with its cutoff for the Day 9 sealed test
    final = new_model().fit(snaps[FEATURES], snaps["label"])
    weights = dict(zip(FEATURES, final[-1].coef_[0].round(2)))
    print(f"\nWhat the final model weighs (per standard deviation): {json.dumps(weights)}")
    joblib.dump({"model": final, "features": FEATURES, "cutoff": cutoff, "recent": RECENT,
                 "trained_on": "data/day8_train", "practice_only": True}, MODEL_FILE)
    print(f"Saved for Day 9: {MODEL_FILE.relative_to(base.ROOT)}")


if __name__ == "__main__":
    main()
