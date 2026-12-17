"""
Track 3, Phase II: how much is overpaid before the supplier report lists each supplier? (synthetic data, practice only)

The report (version 3 in 24_supplier_report.py) lists a supplier at its 10th passed bill priced 1% to 2% over the PO.
Money overpaid up to and including that bill is gone by then. It is the MOST a faster model could save,
and only if the model spotted every supplier on the very first bill.
Also tries lower cutoffs: a faster report is free, but may list more honest suppliers.
Run after 24_supplier_report.py:
    python notebooks/25_speed_test.py
"""
import importlib

import pandas as pd

report = importlib.import_module("24_supplier_report")
harder = report.harder

# ---------- Choices fixed before the run ----------
CUTOFFS = [3, 5, 7, 10]         # suspicious bills needed before a supplier is listed
RUNNING_COST = 15_000           # yearly cost to run a model (estimate from the Day 5 memo). The $50,000 build is NOT included
SCALE = 60_000 / 5_000          # the batch is 5,000 invoices, the company has 60,000 a year


def speed(ready, cutoff):
    """One row per listed supplier: when it was listed, and the overcharge before and after that bill."""
    bills = ready.sort_values(["invoice_date", "invoice_id"])
    suspicious = bills[~bills["held"] & (bills["price_variance_pct"] >= report.COUNT_FROM)]
    nth = suspicious.groupby("vendor_id").cumcount() + 1
    listed_at = suspicious[nth == cutoff].set_index("vendor_id")["invoice_date"]
    # Answer key from here on: for scoring only. Bills on the listing date count as already paid
    steady = bills[bills["true_cause"] == "steady_overcharge"]
    gone = steady["invoice_date"] <= steady["vendor_id"].map(listed_at).fillna(pd.Timestamp.max)
    table = pd.DataFrame({"first_bill": steady.groupby("vendor_id")["invoice_date"].min(),
                          "listed": listed_at.reindex(steady["vendor_id"].unique()),
                          "overpaid": steady.groupby("vendor_id")["overpaid"].sum(),
                          "gone_before_listing": steady[gone].groupby("vendor_id")["overpaid"].sum()})
    table["days_to_list"] = (table["listed"] - table["first_bill"]).dt.days
    honest = (~listed_at.index.isin(table.index)).sum()
    return table, honest


def main():
    clean_batch, receipts = harder.load_batch()
    ready = report.make_batch(clean_batch, receipts, harder.SEED)
    print(f"Batch dates: {ready['invoice_date'].min():%Y-%m-%d} to {ready['invoice_date'].max():%Y-%m-%d}\n")

    table, _ = speed(ready, report.MIN_BILLS)
    total, gone = table["overpaid"].sum(), table["gone_before_listing"].sum()
    print(table.to_string(float_format="{:,.0f}".format))
    print(f"\nOverpaid ${total:,.0f}: ${gone:,.0f} ({gone / total:.0%}) gone before listing, ${total - gone:,.0f} stopped by the report")
    print(f"The most a model could add: ${gone:,.0f} in this batch, or ${gone * SCALE:,.0f} if scaled x{SCALE:.0f}, "
          f"against ${RUNNING_COST:,} a year to run")

    print("\nFaster report: a lower cutoff (this batch, then the range over 10 other random picks)")
    batches = [report.make_batch(clean_batch, receipts, seed) for seed in report.OTHER_SEEDS]
    for cutoff in CUTOFFS:
        table, honest = speed(ready, cutoff)
        others = [speed(batch, cutoff) for batch in batches]
        money = [t["gone_before_listing"].sum() for t, _ in others]
        share = [t["gone_before_listing"].sum() / t["overpaid"].sum() for t, _ in others]
        wrong = [h for _, h in others]
        print(f"   {cutoff:>2} bills: found {table['listed'].notna().sum()} of 5, honest listed {honest:>2}, "
              f"gone ${table['gone_before_listing'].sum():>5,.0f} | others: honest {min(wrong)}-{max(wrong)}, "
              f"gone ${min(money):,.0f}-${max(money):,.0f} ({min(share):.0%}-{max(share):.0%}), "
              f"found all in {sum(t['listed'].notna().all() for t, _ in others)} of 10")


if __name__ == "__main__":
    main()
