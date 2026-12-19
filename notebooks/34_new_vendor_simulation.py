"""
Track 3: what happens to the Window 20 report's savings if 20% of a quarter's invoices come from new vendors
who put freight in the unit price? (synthetic data, practice only)

The report's rule is NOT changed. The same invoices are compared three ways:
    established     the chosen vendors have their full billing history and bill normally
    new             the same vendors and bills, but no history before the quarter
    new + freight   and freight is added to the unit price on every one of their bills
established -> new shows the effect of missing history. new -> new + freight shows the effect of the billing.
Nothing is saved to data/.
    python notebooks/34_new_vendor_simulation.py
"""
from concurrent.futures import ProcessPoolExecutor
import importlib
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from ap_match import match_rules

# ---------- Choices fixed before the run ----------
BATCH_SEEDS = range(9001, 9011)             # 10 new batches, seeds never used before
PICKS = 20                                  # random choices of "new" vendors per batch
OVERCHARGERS = 20                           # of 400 suppliers, as in the sealed test
QUARTER = ("2025-10-01", "2025-12-31")
NEW_SHARE = 0.20                            # share of the quarter's invoices from new vendors
FREIGHT = {"freight 2% to 8%": (0.02, 0.08),       # main case: the lab's existing setting (23_harder_batch.py)
           "freight 1% to 4%": (0.01, 0.04),       # sensitivity
           "freight 0.5% to 2%": (0.005, 0.02)}    # sensitivity: mostly inside the 2% tolerance
COMPANY_QUARTER = 60_000 / 4                # invoices
KEPT = 0.5                                  # [Estimate] half of any overpayment is recovered anyway
REVIEW_COST = 45.0                          # [Estimate] 1 hour per supplier review
HOLD_COST = 0.65 * 15 / 60 * 45             # [Estimate] config/baseline_cost.toml: 65% worked, 15 minutes, $45 an hour
WORKERS = 4

batches = importlib.import_module("27_day8_batches")
window = importlib.import_module("29_window_test")


def measure(bills, guilty, start, scale):
    """One quarter's results, scaled to the company. Only bills the rules passed can be saved by the report."""
    listed = window.window_listing(bills, 20)
    q = bills[bills["invoice_date"] >= start]
    after = q["invoice_date"] > q["vendor_id"].map(listed)          # False when never listed
    steady = q["true_cause"] == "steady_overcharge"
    reviewed = listed[listed >= start].index                        # each supplier is reviewed once, when first listed
    honest = sum(v not in guilty for v in reviewed)
    stopped = q.loc[steady & after & ~q["held"], "overcharge"].sum() * KEPT * scale
    return {"stopped": stopped, "reviews": len(reviewed) * scale, "honest reviews": honest * scale,
            "net": stopped - len(reviewed) * scale * REVIEW_COST, "holds": q["held"].sum() * scale,
            "overcharge on held bills": q.loc[steady & q["held"], "overcharge"].sum() * scale}


def one_batch(seed):
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "batch"
        batches.base_batch(seed, folder)
        df, receipts = batches.load(folder)
    df, suppliers, _ = batches.add_overchargers(df, rng, OVERCHARGERS)
    df = batches.add_other_problems(df, rng)
    bills = batches.prepare.add_features(df.copy(), receipts)
    extra = [c for c in ["true_cause", "overpaid", "invoice_unit_price", "po_unit_price"] if c not in bills]
    bills = bills.merge(df[["invoice_id"] + extra], on="invoice_id", validate="one_to_one")
    assert len(bills) == len(df)
    bills["overcharge"] = bills["overpaid"].where(bills["true_cause"] == "steady_overcharge", 0.0)

    def gap(price):
        return (price / bills["po_unit_price"] - 1) * 100
    known = bills["price_variance_pct"].notna()
    assert np.allclose(gap(bills["invoice_unit_price"])[known], bills["price_variance_pct"][known], atol=0.001)

    start, end = pd.Timestamp(QUARTER[0]), pd.Timestamp(QUARTER[1])
    bills["held"] = match_rules(bills)
    bills = bills[bills["invoice_date"] <= end].copy()
    in_quarter = bills["invoice_date"] >= start
    per_vendor = bills[in_quarter].groupby("vendor_id").size()
    scale = COMPANY_QUARTER / in_quarter.sum()
    guilty = set(suppliers["vendor_id"])

    rows = []
    for pick in range(PICKS):
        order = per_vendor.loc[rng.permutation(per_vendor.index)]
        new = set(order.index[order.cumsum().shift(fill_value=0) < NEW_SHARE * in_quarter.sum()])
        is_new = bills["vendor_id"].isin(new)
        versions = {"established": bills, "new": bills[~is_new | in_quarter]}
        for name, (low, high) in FREIGHT.items():
            b = versions["new"].copy()
            hit = b["vendor_id"].isin(new)
            price = (b.loc[hit, "invoice_unit_price"] * (1 + rng.uniform(low, high, hit.sum()))).round(2)
            b.loc[hit, "price_variance_pct"] = (price / b.loc[hit, "po_unit_price"] - 1) * 100
            b["held"] = match_rules(b)
            versions[f"new + {name}"] = b
        for name, b in versions.items():
            rows.append({"seed": seed, "pick": pick, "version": name,
                         "new share": is_new[in_quarter].mean(), **measure(b, guilty, start, scale)})
    return rows


def main():
    with ProcessPoolExecutor(WORKERS) as pool:
        results = pd.DataFrame([r for rows in pool.map(one_batch, BATCH_SEEDS) for r in rows])
    order = ["established", "new"] + [f"new + {n}" for n in FREIGHT]
    print(f"{len(BATCH_SEEDS)} batches x {PICKS} picks. New vendors: {results['new share'].mean():.1%} of the quarter's invoices")
    print("Averages for one company quarter (15,000 invoices), estimates\n")
    mean = results.groupby("version").mean(numeric_only=True).loc[order].drop(columns=["seed", "pick", "new share"])
    print(mean.round(0).astype(int).to_string())

    base = mean.loc["established"]
    by_batch = results.groupby(["version", "seed"])["net"].mean().unstack("seed")
    print("\nChange from established:")
    for name in order[1:]:
        m = mean.loc[name]
        missed = base["stopped"] - m["stopped"]
        reviews = (m["reviews"] - base["reviews"]) * REVIEW_COST
        drop = by_batch.loc["established"] - by_batch.loc[name]
        print(f"   {name:<25} net {m['net'] / base['net'] - 1:+.0%}   = missed overcharges ${missed:,.0f} + extra reviews ${reviews:,.0f}"
              f"   | batches where net fell: {(drop > 0).sum()} of {len(drop)}, change ${-drop.max():,.0f} to ${-drop.min():,.0f}"
              f"   | extra holds {m['holds'] - base['holds']:,.0f}, costing ${(m['holds'] - base['holds']) * HOLD_COST:,.0f}")


if __name__ == "__main__":
    main()
