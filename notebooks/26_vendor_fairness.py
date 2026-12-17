"""
Track 3: are small vendors flagged unfairly often? (synthetic data, practice only)

A higher FLAG rate is not unfair by itself: a vendor with more bad invoices should be held more often.
The fairness test is the FALSE ALARM rate: of a vendor's GOOD invoices, what share was held?
Compares small, medium and large vendors for:
    1  the Day 5 model at threshold 0.10, on the new batch and on the harder batch
    2  the match rules on the harder batch
    3  the supplier report (24_supplier_report.py): share of HONEST suppliers wrongly listed
Every rate is shown with its counts and a 95% range, because small counts move a lot by chance.
Run after 25_speed_test.py:
    python notebooks/26_vendor_fairness.py
"""
import importlib

import joblib
import numpy as np
import pandas as pd

report = importlib.import_module("24_supplier_report")
classifier = importlib.import_module("12_classifier")
harder = report.harder
ROOT = harder.OUT.parent.parent

# ---------- Choices fixed before the run ----------
THRESHOLD = 0.10                # recommended in 08_evaluate.py
CUTOFFS = [5, 10]               # supplier report: suspicious bills before a supplier is listed
SIZES = {1: "Small", 2: "Medium", 3: "Large"}


def rate(hits, total):
    """Share with its counts and 95% range (Wilson method, which copes with small counts)."""
    if total == 0:
        return "none"
    p, z = hits / total, 1.96
    middle = (p + z**2 / (2 * total)) / (1 + z**2 / total)
    half = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / (1 + z**2 / total)
    return f"{p:6.2%} ({hits} of {total:,}; {max(middle - half, 0):.1%} to {middle + half:.1%})"


def by_size(title, ready, held):
    """Print flag, false alarm and miss rates for each vendor size."""
    print(f"\n{title}")
    for size, name in SIZES.items():
        rows = ready["size"] == size
        good, bad = rows & (ready["is_exception"] == 0), rows & (ready["is_exception"] == 1)
        print(f"   {name:<7} flagged {held[rows].mean():5.1%} | really bad {bad.sum() / rows.sum():5.1%}"
              f" | false alarms {rate((good & held).sum(), good.sum())} | misses {rate((bad & ~held).sum(), bad.sum())}")


def main():
    new = pd.read_csv(ROOT / "data" / "new_batch" / "prepared.csv")
    # Sizes come from the batch itself. The loader in 14_messy_invoices.py fills in "Small" for everyone
    size_of = new.groupby("vendor_id")["vendor_size"].first()
    assert (new.groupby("vendor_id")["vendor_size"].nunique() == 1).all(), "A vendor has two sizes"
    new["size"] = new["vendor_size"]
    print("Vendors:", {name: int((size_of == s).sum()) for s, name in SIZES.items()},
          "| invoices:", {name: int((new["size"] == s).sum()) for s, name in SIZES.items()})

    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")
    clean_batch, receipts = harder.load_batch()
    hard = report.make_batch(clean_batch, receipts, harder.SEED)
    hard["size"] = hard["vendor_id"].map(size_of)
    for title, data in {"1a MODEL at 0.10, new batch": new, "1b MODEL at 0.10, harder batch": hard}.items():
        by_size(title, data, pd.Series(model.predict_proba(data[classifier.FEATURES])[:, 1] >= THRESHOLD, index=data.index))
    by_size("2  MATCH RULES, harder batch", hard, hard["held"])
    steady = hard[hard["true_cause"] == "steady_overcharge"]
    print("   Steady overcharge bills by size:", steady["size"].map(SIZES).value_counts().to_dict())

    print("\n3  SUPPLIER REPORT: honest suppliers wrongly listed")
    table = report.supplier_table(hard)
    table["size"] = size_of
    honest = table[~table["guilty"]]
    for cutoff in CUTOFFS:
        for size, name in SIZES.items():
            group = honest[honest["size"] == size]
            print(f"   {cutoff:>2} bills, {name:<7} {rate((group['count'] >= cutoff).sum(), len(group))}"
                  f" | typical bills per supplier {group['bills'].median():.0f}")
    print("   Suspicious bills as a share of honest suppliers' bills:",
          {name: f"{g['count'].sum() / g['bills'].sum():.1%}" for s, name in SIZES.items()
           for g in [honest[honest["size"] == s]]})

    # Does the pattern hold for other random picks? Same underlying invoices, so not fully independent
    print("\n10 other random picks: rate by size")
    runs = []
    for seed in report.OTHER_SEEDS:
        other = report.make_batch(clean_batch, receipts, seed)
        other["size"] = other["vendor_id"].map(size_of)
        good = other[other["is_exception"] == 0]
        suppliers = report.supplier_table(other)
        suppliers["size"] = size_of
        suppliers = suppliers[~suppliers["guilty"]]
        row = {f"rules {SIZES[s]}": v for s, v in good.groupby("size")["held"].mean().items()}
        row.update({f"report@5 {SIZES[s]}": v for s, v in (suppliers["count"] >= 5).groupby(suppliers["size"]).mean().items()})
        runs.append(row)
    print((pd.DataFrame(runs, index=report.OTHER_SEEDS) * 100).round(1).to_string())


if __name__ == "__main__":
    main()
