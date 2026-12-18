"""
Track 3, Day 8: does a share over RECENT bills fix the share-based report? (synthetic data, practice only)

28_share_report_test.py found that the share over ALL bills so far missed 8 suppliers, all of whom started
overcharging partway through: their honest months diluted the share. This tries a share over each
supplier's last N bills instead, on the same training batch.

Versions, all fixed before the run:
    Day 7 report             list at the 10th suspicious bill                         (reference)
    Share of all bills       5+ suspicious bills and 20%+ of ALL bills so far         (reference, tested in script 28)
    Window 10 / 20 / 30      5+ suspicious bills and 20%+ of the LAST 10 / 20 / 30 bills
Selection rule, written before the run: among the window versions that wrongly list 3% or fewer of honest
suppliers, pick the one that finds the most overcharging suppliers; on a tie, the one with less overcharge
paid before listing. The chosen version is fixed for the sealed test on Day 9.
This is a development result: the choice is made on the training batch, so only the sealed batch can confirm it.
    python notebooks/29_window_test.py
"""
import importlib

import pandas as pd

from ap_match import match_rules

base = importlib.import_module("28_share_report_test")      # same batch, same scoring, same targets

# ---------- Choices fixed before the run ----------
WINDOWS = [10, 20, 30]      # recent bills per supplier
MIN_SUSPICIOUS, SHARE = base.SHARE_BILLS, base.SHARE        # 5 bills and 20%, as approved


def window_listing(bills, n):
    """List a supplier on the first bill where 5+ of its suspicious bills, and 20%+ of its bills,
    fall within its last n bills (fewer at the start). Uses only what AP would see."""
    bills = bills.sort_values(["invoice_date", "invoice_id"]).copy()
    bills["suspicious"] = ~bills["held"] & (bills["price_variance_pct"] >= base.COUNT_FROM)
    by = bills.groupby("vendor_id")
    in_window = by["suspicious"].transform(lambda s: s.rolling(n, min_periods=1).sum())
    window_size = (by.cumcount() + 1).clip(upper=n)
    listed = bills[(in_window >= MIN_SUSPICIOUS) & (in_window / window_size >= SHARE)]
    return listed.groupby("vendor_id")["invoice_date"].min()


def main():
    prepared = pd.read_csv(base.BATCH / "prepared.csv", parse_dates=["invoice_date"])
    prepared["held"] = match_rules(prepared)
    lists = base.listing_dates(prepared)
    for n in WINDOWS:
        lists[f"Window {n}"] = window_listing(prepared, n)    # every version decides before any answer is read

    bills = prepared.merge(pd.read_csv(base.BATCH / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    suppliers = pd.read_csv(base.BATCH / "suppliers_key.csv")
    sizes = pd.read_csv(base.BATCH / "vendors.csv").set_index("vendor_id")["vendor_size"]

    rows = []
    for name, listed_at in lists.items():
        r = base.score(listed_at, bills, suppliers, sizes)
        rows.append({"version": name, "found": r["found"], "partway found": f"{r['found_partway']} of {r['partway']}",
                     "paid before listing": r["gone"] / r["overpaid"], "honest listed": r["honest_listed"],
                     "honest %": r["honest_listed"] / r["honest"], "large honest": r["by_size"]["Large"],
                     "small honest": r["by_size"]["Small"]})
    table = pd.DataFrame(rows).set_index("version")
    print(f"{len(bills):,} invoices, {len(suppliers)} overcharging suppliers, {int((~sizes.index.isin(suppliers['vendor_id'])).sum())} honest\n")
    print(table.to_string(formatters={"paid before listing": "{:.0%}".format, "honest %": "{:.1%}".format}))

    # The selection rule, as written above
    windows = table.loc[[f"Window {n}" for n in WINDOWS]]
    eligible = windows[windows["honest %"] <= base.TARGETS["honest"]]
    if eligible.empty:
        print("\nNo window version keeps honest listings at 3% or less: none is chosen")
        return
    chosen = eligible.sort_values(["found", "paid before listing"], ascending=[False, True]).index[0]
    c = table.loc[chosen]
    print(f"\nChosen by the rule: {chosen}")
    print(f"   targets: found all {'met' if c['found'] == len(suppliers) else 'missed'}, "
          f"24% or less paid {'met' if c['paid before listing'] <= base.TARGETS['gone'] else 'missed'}, "
          f"3% or less honest {'met' if c['honest %'] <= base.TARGETS['honest'] else 'missed'}")


if __name__ == "__main__":
    main()
