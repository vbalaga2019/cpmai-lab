"""
Day 9: can an analyst tell an honest supplier from a real overcharger, using only the bills that triggered the listing?
(synthetic data, practice only; the sealed batch was opened on Day 9, so this is explanation, not a test of the report)

For each of the 30 listed suppliers: take the suspicious bills among its last 20 on the day it was listed.
Clues, all fixed before the run and all visible without the answer key:
    size          average price gap
    steadiness    spread of the gaps (standard deviation): small = steady
    same gap      most bills that sit within 0.1 point of each other: another way to see steadiness
    count         number of suspicious bills
How well a clue separates: take one real overcharger and one honest supplier at random. How often does the clue
rank them correctly? 50% is a coin toss, 100% is perfect.
    python notebooks/38_explain_listings.py
"""
import importlib

import pandas as pd

opened = importlib.import_module("33_open_day9_batch")      # the fixed report and the batch
base = opened.base
WIDTH = 0.1                 # points: "the same gap", allowing for prices rounded to a cent


def trigger_bills(bills, vendor, listed_on):
    """The suspicious bills among the supplier's last 20, up to the bill that caused the listing."""
    b = bills[bills["vendor_id"] == vendor].sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True)
    b["suspicious"] = ~b["held"] & (b["price_variance_pct"] >= base.COUNT_FROM)
    in_window = b["suspicious"].rolling(opened.WINDOW, min_periods=1).sum()
    first = b.index[in_window >= opened.window.MIN_SUSPICIOUS][0]
    assert b.loc[first, "invoice_date"] == listed_on, f"{vendor}: listing date does not match the report"
    last = b.loc[max(0, first - opened.WINDOW + 1):first]
    return last[last["suspicious"]], len(last)


def clues(t, bills_seen):
    gaps = t["price_variance_pct"].sort_values()
    return {"size": gaps.mean(), "steadiness": gaps.std(),
            "same gap": max(int(gaps.between(g, g + WIDTH).sum()) for g in gaps),
            "count": len(t), "bills seen": bills_seen, "orders": t["po_number"].nunique()}


def separates(values, real, higher_is_real=True):
    """Share of real/honest pairs the clue ranks correctly. A tie counts as half."""
    r, h = values[real], values[~real]
    wins = sum((a > b) + 0.5 * (a == b) for a in r for b in h) / (len(r) * len(h))
    return wins if higher_is_real else 1 - wins


def main():
    # ---------- 1. What the analyst sees ----------
    bills, listed = opened.list_suppliers(opened.SEALED / "prepared_questions.csv")
    triggers = {v: trigger_bills(bills, v, d) for v, d in listed.items()}
    table = pd.DataFrame({v: clues(*t) for v, t in triggers.items()}).T
    table["listed"] = listed

    # ---------- 2. Now read the answers ----------
    key = pd.read_csv(opened.SEALED / "answers" / "answer_key.csv")
    suppliers = pd.read_csv(opened.SEALED / "answers" / "suppliers_key.csv").set_index("vendor_id")
    table["real"] = table.index.isin(suppliers.index)
    steady = bills.merge(key, on="invoice_id").query("true_cause == 'steady_overcharge'")
    gone = steady["overpaid"].where(steady["invoice_date"] <= steady["vendor_id"].map(listed), 0)
    table["paid first"] = gone.groupby(steady["vendor_id"]).sum() / steady.groupby("vendor_id")["overpaid"].sum()

    real = table["real"]
    print(f"{len(table)} listed suppliers: {real.sum()} real overchargers, {(~real).sum()} honest\n")
    print("MIDDLE VALUE OF EACH CLUE")
    middle = table.groupby("real")[["size", "steadiness", "same gap", "count", "orders"]].median().rename({True: "Real", False: "Honest"})
    print(middle.astype(float).round(2).to_string())
    print("\nHOW OFTEN EACH CLUE RANKS A REAL AND AN HONEST SUPPLIER CORRECTLY")
    for clue, higher in {"size": True, "steadiness": False, "same gap": True, "count": True}.items():
        print(f"   {clue:<11} {separates(table[clue].astype(float), real, higher):.0%}")
    print("\nALL 30, steadiest first")
    print(table.sort_values("steadiness")[["real", "size", "steadiness", "same gap", "count", "orders"]]
          .astype({"size": float, "steadiness": float}).round(2).to_string())

    # ---------- 3. Three examples, picked by rule ----------
    def middle_one(group, by):
        ordered = group.sort_values(by, kind="stable")
        return ordered.index[len(ordered) // 2]
    examples = {"REAL, middle case by share paid first": middle_one(table[real], "paid first"),
                "HONEST, middle case by steadiness": middle_one(table[~real], "steadiness"),
                "REAL, listed very late": "V297"}
    sizes = pd.read_csv(opened.SEALED / "vendors.csv").set_index("vendor_id")["vendor_size"]
    for title, v in examples.items():
        t, seen = triggers[v]
        row = table.loc[v]
        print(f"\n{title}: {v} ({sizes[v]}), listed {listed[v].date()}, {len(t)} suspicious of its last {seen} bills")
        show = t.merge(key[["invoice_id", "true_cause"]], on="invoice_id")
        print(show[["invoice_id", "invoice_date", "po_number", "price_variance_pct", "price_variance_usd", "invoice_amount", "true_cause"]].to_string(index=False))
        if row["real"]:
            s = suppliers.loc[v]
            mine = steady[steady["vendor_id"] == v].sort_values("invoice_date")
            print(f"   Truth: {s['rate_pct']}% on {s['overcharged_bills']} bills, {mine['invoice_date'].min().date()} to "
                  f"{mine['invoice_date'].max().date()}; ${mine['overpaid'].sum():,.0f} in all, {row['paid first']:.0%} paid before listing")
            if title.endswith("late"):
                top = mine.nlargest(3, "overpaid")
                print("   Its largest overcharges:", [(d.date().isoformat(), float(o)) for d, o in zip(top["invoice_date"], top["overpaid"])])
                print(f"   Overcharged bills up to listing: {(mine['invoice_date'] <= listed[v]).sum()} of {len(mine)}")


if __name__ == "__main__":
    main()
