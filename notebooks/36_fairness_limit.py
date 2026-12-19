"""
Day 9: what would it cost to wrongly list 3% or fewer honest suppliers in EVERY size group? (synthetic data, practice only)

The report lists a supplier after 5 suspicious bills in its last 20. Asking for more bills protects honest suppliers
but is slower. (The 20% share test never matters here: 5 of 20 is already 25%.)

Choosing rule, written before the run: the SMALLEST number of bills, from 5 to 15, that keeps the limit on the five
choosing batches. Two versions:
    one number for all     the same number of bills for every supplier
    a number per size      chosen separately for small, medium and large suppliers
Both are then scored on five other batches. The approved report is not changed: that needs a new sealed batch and a gate.
Nothing is saved to data/.
    python notebooks/36_fairness_limit.py
"""
from concurrent.futures import ProcessPoolExecutor
import importlib
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from ap_match import match_rules

# ---------- Choices fixed before the run ----------
CHOOSE, CHECK = range(9101, 9106), range(9106, 9111)    # seeds never used before
OVERCHARGERS = 20                                       # of 400 suppliers, as in the sealed test
LIMIT = 0.03                                            # honest suppliers wrongly listed, in each size group
BILLS = range(5, 16)                                    # 5 is today's report
SIZES = ["Small", "Medium", "Large"]
WORKERS = 4

batches = importlib.import_module("27_day8_batches")
window = importlib.import_module("29_window_test")


def one_batch(seed):
    """Counts and dollars for each number of bills and supplier size."""
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "batch"
        batches.base_batch(seed, folder)
        df, receipts = batches.load(folder)
        size = pd.read_csv(folder / "vendors.csv").set_index("vendor_id")["vendor_size"]
    df, suppliers, _ = batches.add_overchargers(df, rng, OVERCHARGERS)
    df = batches.add_other_problems(df, rng)
    bills = batches.prepare.add_features(df.copy(), receipts)
    bills["held"] = match_rules(bills)
    steady = df[df["true_cause"] == "steady_overcharge"]
    guilty = size.index.isin(suppliers["vendor_id"])

    rows = []
    for k in BILLS:
        window.MIN_SUSPICIOUS = k                              # the only thing that changes
        listed_at = window.window_listing(bills, 20)
        listed = size.index.isin(listed_at.index)
        never = df["invoice_date"].max() + pd.Timedelta(days=1)
        # When each bill's supplier was listed. reindex also works when nobody is listed, at the strictest settings
        when = listed_at.reindex(steady["vendor_id"]).set_axis(steady.index).fillna(never)
        paid = steady["invoice_date"] <= when                  # as scored on Day 8
        for s in SIZES:
            group, money = (size == s).to_numpy(), steady["vendor_id"].map(size) == s
            rows.append({"seed": seed, "bills": k, "size": s,
                         "honest": (group & ~guilty).sum(), "honest_listed": (group & ~guilty & listed).sum(),
                         "guilty": (group & guilty).sum(), "found": (group & guilty & listed).sum(),
                         "overpaid": steady.loc[money, "overpaid"].sum(), "paid": steady.loc[money & paid, "overpaid"].sum()})
    return rows


def pick(data, setting):
    """Rows for one version: setting gives the number of bills for each size."""
    return data[data["bills"] == data["size"].map(setting)]


def line(name, setting, data):
    d = pick(data, setting)
    total, by = d.sum(numeric_only=True), d.groupby("size")[["honest_listed", "honest"]].sum()
    wrong = {s: f"{by.loc[s, 'honest_listed'] / by.loc[s, 'honest']:.1%}" for s in SIZES}
    return {"": name, "bills S/M/L": "/".join(str(setting[s]) for s in SIZES),
            "found": f"{total['found']:.0f} of {total['guilty']:.0f}", "paid before listing": f"{total['paid'] / total['overpaid']:.1%}",
            **{f"{s} wrong": wrong[s] for s in SIZES},
            "names real": f"{total['found'] / (total['found'] + total['honest_listed']):.0%}"}


def main():
    with ProcessPoolExecutor(WORKERS) as pool:
        data = pd.DataFrame([r for rows in pool.map(one_batch, [*CHOOSE, *CHECK]) for r in rows])
    choosing, checking = data[data["seed"].isin(CHOOSE)], data[data["seed"].isin(CHECK)]

    # ---------- Choose on the first five batches ----------
    g = choosing.groupby(["bills", "size"])[["honest_listed", "honest"]].sum()
    rate = (g["honest_listed"] / g["honest"]).unstack("size")[SIZES]
    print("CHOOSING BATCHES: honest suppliers wrongly listed, by bills needed")
    print(rate.map("{:.1%}".format).to_string(), "\n")
    fits = rate <= LIMIT
    assert fits.any().all() and fits.all(axis=1).any(), "No setting keeps the limit"
    same = int(fits.all(axis=1).idxmax())                       # first row where every size is inside the limit
    versions = {"Today's report": dict.fromkeys(SIZES, 5), "One number for all": dict.fromkeys(SIZES, same),
                "A number per size": {s: int(fits[s].idxmax()) for s in SIZES}}

    # ---------- Score on the other five ----------
    for title, part in {"CHOOSING BATCHES": choosing, "CHECKING BATCHES (the fair comparison)": checking}.items():
        print(title)
        print(pd.DataFrame([line(n, v, part) for n, v in versions.items()]).to_string(index=False), "\n")

    print("WHO IS FOUND, AND HOW LATE, BY SIZE (checking batches)")
    for name, setting in versions.items():
        d = pick(checking, setting).groupby("size")[["found", "guilty", "paid", "overpaid"]].sum().loc[SIZES]
        print(f"   {name:<20}" + ", ".join(f"{s} {r.found:.0f} of {r.guilty:.0f} ({r.paid / r.overpaid:.0%} paid first)"
                                            for s, r in d.iterrows()))


if __name__ == "__main__":
    main()
