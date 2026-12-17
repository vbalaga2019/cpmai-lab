"""
Track 3, Phase II: can a simple supplier report find steady overcharges, with no AI? (synthetic data, practice only)

The match rules check one bill at a time, so a supplier who stays just under the 2% tolerance is never held.
This looks across each supplier's bills instead. Three versions, all fixed before the first run:
    1  all bills: average price more than 1% over the PO
    2  passed bills only: the same average, without the bills the match rules already hold
    3  count: 10 or more passed bills priced 1% to 2% over the PO
Then repeats the test on 10 other random picks of suppliers and invoices.
Run after 23_harder_batch.py:
    python notebooks/24_supplier_report.py
"""
import importlib

import numpy as np
import pandas as pd

from ap_match import match_rules

# ---------- Choices fixed before the run ----------
AVERAGE_OVER = 1.0              # list a supplier whose average is more than this % over the PO
COUNT_FROM = 1.0                # version 3 counts passed bills at least this % over (the rules hold above 2%)
MIN_BILLS = 10                  # and lists a supplier with this many
OTHER_SEEDS = range(100, 110)   # the 10 other random picks

harder = importlib.import_module("23_harder_batch")


def make_batch(clean_batch, receipts, seed):
    """Build the harder batch and apply the match rules."""
    df = harder.add_problems(clean_batch, np.random.default_rng(seed))
    ready = harder.prepare.add_features(df.copy(), receipts).merge(
        df[["invoice_id", "true_cause", "overpaid"]], on="invoice_id", validate="one_to_one")
    ready["held"] = match_rules(ready)
    return ready


def supplier_table(ready):
    """One row per supplier, with the numbers each version needs."""
    passed = ready[~ready["held"]]
    steady = ready[ready["true_cause"] == "steady_overcharge"]
    table = pd.DataFrame({
        "bills": ready.groupby("vendor_id").size(),
        "avg_all": ready.groupby("vendor_id")["price_variance_pct"].mean(),
        "avg_passed": passed.groupby("vendor_id")["price_variance_pct"].mean(),
        "count": passed[passed["price_variance_pct"] >= COUNT_FROM].groupby("vendor_id").size(),
        "overpaid": steady.groupby("vendor_id")["overpaid"].sum(),     # answer key: for scoring only
    }).fillna({"count": 0, "overpaid": 0})
    table["guilty"] = table["overpaid"] > 0                            # answer key: for scoring only
    return table


def versions(table):
    """Which suppliers does each version list?"""
    return {"1 all bills, average": table["avg_all"] > AVERAGE_OVER,
            "2 passed bills, average": table["avg_passed"] > AVERAGE_OVER,
            "3 passed bills, count": table["count"] >= MIN_BILLS}


def main():
    clean_batch, receipts = harder.load_batch()
    table = supplier_table(make_batch(clean_batch, receipts, harder.SEED))
    guilty = table["guilty"]
    print(f"{len(table)} suppliers, {guilty.sum()} overcharging\n")
    print("Version                    found   honest suppliers listed")
    for name, listed in versions(table).items():
        print(f"{name:<25} {(listed & guilty).sum():>2} of {guilty.sum()}   {(listed & ~guilty).sum():>5}")

    print("\nThe overcharging suppliers")
    print(table[guilty].drop(columns="guilty").round(2).to_string())
    print("\nHighest honest suppliers, by count:", table.loc[~guilty, "count"].nlargest(5).astype(int).to_dict())
    print("Highest honest suppliers, by average of passed bills:",
          table.loc[~guilty, "avg_passed"].nlargest(5).round(2).to_dict())

    print(f"\n{len(OTHER_SEEDS)} other random picks: found (of 5) / honest suppliers listed")
    runs = []
    for seed in OTHER_SEEDS:
        other = supplier_table(make_batch(clean_batch, receipts, seed))
        runs.append({name: f"{(listed & other['guilty']).sum()} / {(listed & ~other['guilty']).sum()}"
                     for name, listed in versions(other).items()})
    print(pd.DataFrame(runs, index=OTHER_SEEDS).to_string())


if __name__ == "__main__":
    main()
