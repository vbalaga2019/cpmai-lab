"""
Track 3, Day 8: test the share-based supplier report on the NEW training batch (synthetic data, practice only).

Gate condition 7 (pm-artifacts/07-track-3-phase-1-2-gates.md): the share-based cutoff is fixed and tested first.
On Day 7 it was tuned on data already seen; this is its first test on data made after it was chosen.

A "suspicious" bill: the match rules let it through, and it is priced 1% or more over the PO
(over 2% the rules hold it). Two versions of the report, both fixed before the run:
    Day 7 report:      list a supplier at its 10th suspicious bill
    Share-based:       list a supplier on the first bill where it has 5 or more suspicious bills
                       AND they are 20% or more of ALL its bills so far
Judged against the approved success criteria (pm-artifacts/07-track-3-scope-statement.md).
The answer key is read only after both versions have listed their suppliers.
Run after 27_day8_batches.py:
    python notebooks/28_share_report_test.py
"""
from pathlib import Path

import pandas as pd

from ap_match import match_rules

# ---------- Choices fixed before the run ----------
COUNT_FROM = 1.0            # % over the PO that makes a passed bill suspicious (as in 24_supplier_report.py)
DAY7_BILLS = 10             # the Day 7 report
SHARE_BILLS, SHARE = 5, 0.20   # the share-based report: approved for testing on 2026-12-17
TARGETS = {"found": 1.0, "gone": 0.24, "honest": 0.03}   # all found, 24% or less paid before listing, 3% or less honest listed
SCALE = 60_000 / 20_400     # the company has about 60,000 invoices a year
RECOVERED = 0.5             # [Estimate] half of any overpayment is recovered later (as on Day 7)

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "data" / "day8_train"


def listing_dates(bills):
    """When each version lists each supplier. Uses only what AP would see: no answer key."""
    bills = bills.sort_values(["invoice_date", "invoice_id"]).copy()
    bills["suspicious"] = ~bills["held"] & (bills["price_variance_pct"] >= COUNT_FROM)
    by = bills.groupby("vendor_id")
    bills["so_far"] = by.cumcount() + 1                       # all of this supplier's bills up to this one
    bills["suspicious_so_far"] = by["suspicious"].cumsum()
    day7 = bills[bills["suspicious"] & (bills["suspicious_so_far"] == DAY7_BILLS)]
    share = bills[(bills["suspicious_so_far"] >= SHARE_BILLS)
                  & (bills["suspicious_so_far"] / bills["so_far"] >= SHARE)]
    return {"Day 7 report (10 bills)": day7.groupby("vendor_id")["invoice_date"].min(),
            "Share-based (5 bills and 20%)": share.groupby("vendor_id")["invoice_date"].min()}


def score(listed_at, bills, suppliers, sizes):
    """Answer key from here on. Bills on the listing date count as already paid."""
    steady = bills[bills["true_cause"] == "steady_overcharge"]
    guilty = set(suppliers["vendor_id"])
    honest = sizes[~sizes.index.isin(guilty)]
    never = bills["invoice_date"].max() + pd.Timedelta(days=1)   # a supplier never listed: every bill was paid
    gone = steady["invoice_date"] <= steady["vendor_id"].map(listed_at).fillna(never)
    wrongly = honest[honest.index.isin(listed_at.index)]
    found = suppliers["vendor_id"].isin(listed_at.index)
    return {
        "found": found.sum(), "of": len(suppliers),
        "found_partway": found[suppliers["starts_partway"]].sum(), "partway": suppliers["starts_partway"].sum(),
        "overpaid": steady["overpaid"].sum(), "gone": steady.loc[gone, "overpaid"].sum(),
        "honest_listed": len(wrongly), "honest": len(honest),
        "by_size": {s: f"{(wrongly == s).sum()} of {(honest == s).sum()}" for s in ["Small", "Medium", "Large"]},
        "missed": suppliers.loc[~found, ["vendor_id", "overcharged_bills", "rate_pct", "starts_partway"]],
    }


def main():
    prepared = pd.read_csv(BATCH / "prepared.csv", parse_dates=["invoice_date"])
    prepared["held"] = match_rules(prepared)
    lists = listing_dates(prepared)                           # both reports decide before any answer is read

    answers = pd.read_csv(BATCH / "answer_key.csv")
    bills = prepared.merge(answers, on="invoice_id", validate="one_to_one")
    suppliers = pd.read_csv(BATCH / "suppliers_key.csv")
    sizes = pd.read_csv(BATCH / "vendors.csv").set_index("vendor_id")["vendor_size"]

    print(f"{len(bills):,} invoices, {sizes.size} suppliers, {len(suppliers)} overcharging\n")
    for name, listed_at in lists.items():
        r = score(listed_at, bills, suppliers, sizes)
        share_gone = r["gone"] / r["overpaid"]
        checks = {"found": r["found"] / r["of"] >= TARGETS["found"], "gone": share_gone <= TARGETS["gone"],
                  "honest": r["honest_listed"] / r["honest"] <= TARGETS["honest"]}
        print(name)
        print(f"   found                {r['found']} of {r['of']}   (partway starters: {r['found_partway']} of {r['partway']})"
              f"   {'meets' if checks['found'] else 'misses'} target: all")
        print(f"   paid before listing  ${r['gone']:,.0f} of ${r['overpaid']:,.0f} ({share_gone:.0%})"
              f"   {'meets' if checks['gone'] else 'misses'} target: 24% or less")
        print(f"   honest listed        {r['honest_listed']} of {r['honest']} ({r['honest_listed'] / r['honest']:.1%})"
              f"   {'meets' if checks['honest'] else 'misses'} target: 3% or less")
        print(f"   honest listed by size: {r['by_size']}")
        print(f"   a year (x{SCALE:.1f}, half recovered): ${r['gone'] * SCALE * (1 - RECOVERED):,.0f} lost before listing")
        print(f"   ALL TARGETS MET: {all(checks.values())}")
        if len(r["missed"]):
            print("   missed suppliers:\n" + r["missed"].to_string(index=False))
        print()


if __name__ == "__main__":
    main()
