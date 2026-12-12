"""
Step 1: Create a synthetic Procure-to-Pay (P2P) practice dataset.

All data is made up. Run from anywhere:  python notebooks/01_generate_data.py
Output goes to data/: vendors, purchase_orders, goods_receipts, invoices, answer_key
"""
from pathlib import Path

import numpy as np
import pandas as pd

# ---------- Settings you can change (these are choices, not facts) ----------
SEED = 42                # same seed = same data every run
N_VENDORS = 100
N_INVOICES = 5000
N_PRICE = 475            # price variance exceptions
N_SHORT = 385            # quantity short exceptions
N_DUPLICATE = 40         # duplicate invoices (0.8%; real rates are usually under 1%)
PRICE_TOLERANCE = 0.02   # the match allows up to 2% above the PO price
SPLIT_SHARE = 0.25       # orders of 20+ units that ship and bill in 2 or 3 parts
EQUAL_SHARE = 0.50       # split orders where every part is the same size
EARLY_SHARE = 0.40       # quantity shorts where the invoice arrives before any goods
REISSUED_SHARE = 0.40    # duplicates sent again under a new invoice number
ODD_FORMAT_SHARE = 0.03  # normal invoices typed in a format the vendor does not use
# Realism dial, OFF by default so the Week 1 data stays exactly the same.
# At 0, every price exception is 3-15% over the PO and every clean bill is within 1.5%,
# so the 2% match rule cannot lose: the result is built into the data.
# Above 0, that share of price exceptions becomes a small overcharge under 2% (the rule misses it),
# and the same number of clean bills carry a price rise the buyer agreed but never put on the PO
# (the rule holds them). notebooks/20_stress_the_verdict.py turns this dial.
PRICE_OVERLAP = 0.0

N_GENUINE = N_INVOICES - N_DUPLICATE
HOLIDAYS = ["2025-01-01", "2025-05-26", "2025-07-04", "2025-09-01", "2025-11-27",
            "2025-12-25", "2026-01-01"]
DATA = Path(__file__).resolve().parent.parent / "data"
rng = np.random.default_rng(SEED)


def add_workdays(dates, days):
    """Move dates by a number of working days, skipping weekends and holidays."""
    start = pd.Series(dates).to_numpy().astype("datetime64[D]")
    return pd.to_datetime(np.busday_offset(start, days, roll="forward", holidays=HOLIDAYS))


def format_invoice_number(number, style):
    """Four ways to write the same invoice number."""
    return [f"INV-{number}", f"INV{number}", f"{number:08d}", f"{number}"][style]


# ---------- 1. Vendors ----------
# Typical unit price, typical quantity and pack size for each category
category_info = pd.DataFrame(
    {"price": [12, 45, 600, 2.5, 15], "quantity": [800, 20, 5, 3000, 30], "pack": [10, 1, 1, 100, 1]},
    index=["Raw Materials", "MRO", "IT", "Packaging", "Office Supplies"])
first = ["Alder", "Birch", "Cedar", "Delta", "Ember", "Falcon", "Granite", "Harbor", "Iris", "Juniper"]
second = ["Supply", "Industrial", "Trading", "Partners", "Products",
          "Works", "Group", "Solutions", "Distribution", "Company"]
names = [f"{a} {b} (Fictional)" for a in first for b in second]   # 100 unique names

vendors = pd.DataFrame({
    "vendor_id": [f"V{i:03d}" for i in range(1, N_VENDORS + 1)],
    "vendor_name": rng.permutation(names)[:N_VENDORS],
    "vendor_size": rng.choice(["Small", "Medium", "Large"], N_VENDORS, p=[0.5, 0.3, 0.2]),
    "category": rng.choice(category_info.index, N_VENDORS),
})

# ---------- 2. Purchase orders (one line each) ----------
# Larger vendors receive more POs, and bigger ones
volume = vendors["vendor_size"].map({"Small": 1, "Medium": 2, "Large": 4})
pos = pd.DataFrame({
    "vendor_id": rng.choice(vendors["vendor_id"], N_GENUINE, p=volume / volume.sum()),
}).merge(vendors, on="vendor_id", how="left")
typical = category_info.loc[pos["category"]].reset_index(drop=True)
size_factor = pos["vendor_size"].map({"Small": 0.5, "Medium": 1, "Large": 2.5})
# Lognormal gives many small values and a few very large ones, like real spend
pos["po_unit_price"] = (typical["price"] * rng.lognormal(0, 0.6, N_GENUINE)).clip(lower=1).round(2)
packs = (typical["quantity"] * size_factor * rng.lognormal(0, 0.8, N_GENUINE) / typical["pack"]).round()
pos["po_quantity"] = (packs.clip(lower=1) * typical["pack"]).astype(int)
pos["po_number"] = [f"PO{i}" for i in range(100001, 100001 + N_GENUINE)]

# ---------- 3. Deliveries: most orders arrive once, some in 2 or 3 parts ----------
deliveries = []
for row in pos.itertuples():
    remaining = N_GENUINE - len(deliveries)
    if remaining == 0:
        break
    quantity, parts = row.po_quantity, 1
    if quantity >= 20 and rng.random() < SPLIT_SHARE:
        parts = min(rng.choice([2, 3], p=[0.7, 0.3]), remaining)
    if parts == 1:
        sizes = [quantity]
    elif rng.random() < EQUAL_SHARE:
        sizes = [quantity // parts] * parts
    else:
        sizes = [int(quantity * share) for share in ([0.6] if parts == 2 else [0.55, 0.30])]
        sizes.append(quantity - sum(sizes))
    pos.loc[row.Index, "po_quantity"] = sum(sizes)   # equal parts may round the order down
    workdays = rng.integers(3, 21)
    for part, size in enumerate(sizes, start=1):
        deliveries.append((row.po_number, part, part == parts, size, workdays))
        workdays += rng.integers(5, 21)              # gap before the next delivery

bills = pd.DataFrame(deliveries, columns=["po_number", "part", "last_part", "invoice_quantity", "workdays"])
pos = pos[pos["po_number"].isin(bills["po_number"])].copy()   # keep only the POs we used
# Spread those POs across 2025, with PO numbers in date order
pos["po_date"] = np.sort(add_workdays(
    pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, len(pos)), unit="D"), 0))
bills = bills.merge(pos, on="po_number", how="left")
bills["delivery_date"] = add_workdays(bills["po_date"], bills["workdays"])

# ---------- 4. Choose which invoices go wrong ----------
# The hidden pattern: some vendor sizes and categories carry more risk
price_risk = bills["category"].map(
    {"Raw Materials": 4, "MRO": 2, "IT": 1, "Packaging": 1, "Office Supplies": 1})
short_risk = (bills["vendor_size"].map({"Small": 3, "Medium": 1.5, "Large": 1})
              * np.where(bills["category"] == "Packaging", 2, 1)
              * bills["last_part"])    # only the last delivery on an order can be short
duplicate_risk = bills["vendor_size"].map({"Small": 4, "Medium": 2, "Large": 1})
bills["true_cause"] = "clean"


def pick_clean(count, risk):
    """Pick invoices that have no problem yet; higher risk = more likely to be picked."""
    weights = risk[bills["true_cause"] == "clean"]
    return rng.choice(weights.index, count, replace=False, p=weights / weights.sum())


bills.loc[pick_clean(N_PRICE, price_risk), "true_cause"] = "price_variance"
bills.loc[pick_clean(N_SHORT, short_risk), "true_cause"] = "quantity_short"
to_duplicate = pick_clean(N_DUPLICATE, duplicate_risk)   # the originals stay clean

# ---------- 5. Goods receipts on file when the last invoice was matched ----------
is_short = bills["true_cause"] == "quantity_short"
early = is_short & ((rng.random(N_GENUINE) < EARLY_SHARE) | (bills["invoice_quantity"] == 1))
received_share = np.where(is_short, rng.uniform(0.50, 0.95, N_GENUINE), 1.0)
bills["received_quantity"] = np.floor(bills["invoice_quantity"] * received_share).astype(int)
receipts = bills.loc[~early, ["po_number", "delivery_date", "received_quantity"]].rename(
    columns={"delivery_date": "receipt_date"}).sort_values(["receipt_date", "po_number"])
receipts.insert(0, "receipt_number", [f"GR{i}" for i in range(500001, 500001 + len(receipts))])

# ---------- 6. Invoice dates and prices ----------
# Usually 0-7 working days after delivery; a quarter of bills wait for month-end
after = add_workdays(bills["delivery_date"], rng.integers(0, 8, N_GENUINE))
month_end = pd.to_datetime(np.busday_offset(      # last working day of the delivery month
    (bills["delivery_date"] + pd.offsets.MonthEnd(0)).to_numpy().astype("datetime64[D]"),
    0, roll="backward", holidays=HOLIDAYS))
before = add_workdays(bills["delivery_date"], -rng.integers(1, 4, N_GENUINE))
bills["invoice_date"] = np.select([early, rng.random(N_GENUINE) < 0.25], [before, month_end], default=after)
# A vendor bills the parts of an order in sequence
bills["invoice_date"] = bills.groupby("po_number")["invoice_date"].cummax()

# About 60% of orders are billed at the exact PO price; the rest are within 1.5%
po_difference = pd.Series(np.where(rng.random(len(pos)) < 0.6, 0, rng.uniform(-0.015, 0.015, len(pos))),
                          index=pos["po_number"])
price_change = np.where(bills["true_cause"] == "price_variance",
                        rng.uniform(0.03, 0.15, N_GENUINE), bills["po_number"].map(po_difference))
if PRICE_OVERLAP > 0:   # only draws extra random numbers when the dial is on, so the default data is unchanged
    n_overlap = round(N_PRICE * PRICE_OVERLAP)
    hidden = rng.choice(np.flatnonzero(bills["true_cause"] == "price_variance"), n_overlap, replace=False)
    price_change[hidden] = rng.uniform(0.005, 0.019, n_overlap)     # real overcharge, under the 2% rule
    agreed = rng.choice(np.flatnonzero(bills["true_cause"] == "clean"), n_overlap, replace=False)
    price_change[agreed] = rng.uniform(0.025, 0.06, n_overlap)      # agreed rise, PO never updated: still clean
bills["invoice_unit_price"] = (bills["po_unit_price"] * (1 + price_change)).round(2)

# ---------- 7. Add the duplicates: the same bill sent again, 5-30 working days later ----------
bills["copy_of"] = -1
bills["original"] = bills.index
duplicates = bills.loc[to_duplicate].copy()
duplicates["invoice_date"] = add_workdays(duplicates["invoice_date"], rng.integers(5, 31, N_DUPLICATE))
duplicates["true_cause"] = "duplicate"
reissued = rng.random(N_DUPLICATE) < REISSUED_SHARE
duplicates["copy_of"] = np.where(reissued, -1, duplicates["original"])   # -1 = gets its own number
duplicates["original"] = -1
invoices = pd.concat([bills, duplicates]).sort_values(
    ["invoice_date", "po_number", "part"], kind="stable").reset_index(drop=True)
invoices["invoice_id"] = [f"I{i:05d}" for i in range(1, N_INVOICES + 1)]

# Invoice numbers rise over time, and each vendor has one usual format
start = pd.Series(rng.integers(1000, 90000, N_VENDORS), index=vendors["vendor_id"])
style = pd.Series(rng.integers(0, 4, N_VENDORS), index=vendors["vendor_id"])
invoices["step"] = rng.integers(1, 15, N_INVOICES)   # vendors bill other customers too
number = invoices["vendor_id"].map(start) + invoices.groupby("vendor_id")["step"].cumsum()
retyped = invoices["copy_of"] >= 0                   # same number, typed differently
number_of_original = number[invoices["original"] >= 0].set_axis(
    invoices.loc[invoices["original"] >= 0, "original"])
number = number.where(~retyped, invoices["copy_of"].map(number_of_original)).astype(int)
odd = retyped | (rng.random(N_INVOICES) < ODD_FORMAT_SHARE)
final_style = (invoices["vendor_id"].map(style) + np.where(odd, rng.integers(1, 4, N_INVOICES), 0)) % 4
invoices["invoice_number"] = [format_invoice_number(n, s) for n, s in zip(number, final_style)]
invoices["invoice_amount"] = (invoices["invoice_quantity"] * invoices["invoice_unit_price"]).round(2)

# ---------- 8. Save (the cause goes ONLY in the answer key) ----------
DATA.mkdir(exist_ok=True)
vendors.to_csv(DATA / "vendors.csv", index=False)
pos[["po_number", "vendor_id", "po_date", "po_quantity", "po_unit_price"]
    ].to_csv(DATA / "purchase_orders.csv", index=False)
receipts.to_csv(DATA / "goods_receipts.csv", index=False)
invoices[["invoice_id", "invoice_number", "vendor_id", "po_number", "invoice_date",
          "invoice_quantity", "invoice_unit_price", "invoice_amount"]
         ].to_csv(DATA / "invoices.csv", index=False)
invoices[["invoice_id", "true_cause"]].to_csv(DATA / "answer_key.csv", index=False)

# ---------- 9. Check: how well do simple rules find what we planted? ----------
# Read the saved files back, as an analyst would
check = (pd.read_csv(DATA / "invoices.csv", dtype={"invoice_number": str})
         .merge(pd.read_csv(DATA / "purchase_orders.csv").drop(columns="vendor_id"), on="po_number")
         .merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
         .sort_values("invoice_id").reset_index(drop=True))
saved_receipts = pd.read_csv(DATA / "goods_receipts.csv")

# Running match: total billed on the PO so far against total received so far
billed = check.groupby("po_number")["invoice_quantity"].cumsum()
both = check[["invoice_id", "po_number", "invoice_date"]].merge(saved_receipts, on="po_number")
in_time = both[both["receipt_date"] <= both["invoice_date"]]
received = check["invoice_id"].map(in_time.groupby("invoice_id")["received_quantity"].sum()).fillna(0)

price_rule = check["invoice_unit_price"] > (check["po_unit_price"] * (1 + PRICE_TOLERANCE)).round(6)
running_rule = billed > received
repeat_rule = check.duplicated(["po_number", "invoice_quantity", "invoice_unit_price"])
digits = check["invoice_number"].str.replace(r"\D", "", regex=True).astype(int)   # INV-01042 -> 1042
number_rule = check.assign(digits=digits).duplicated(["vendor_id", "digits"])

truth = check["true_cause"]
is_duplicate, is_exception = truth == "duplicate", truth != "clean"
assert len(check) == N_INVOICES, "Expected exactly 5,000 invoices"
assert 0.15 <= is_exception.mean() <= 0.20, "Exceptions should be 15-20% of invoices"
if PRICE_OVERLAP == 0:   # with the dial on, disagreement is the point
    assert (price_rule == (truth == "price_variance")).all(), "Price rule and answer key disagree"
assert running_rule[truth == "quantity_short"].all(), "A quantity short was not visible"
assert repeat_rule[is_duplicate].all(), "A duplicate was not visible"


def score(name, flagged, target):
    """Print how many flags were right, and how much of the target was found."""
    right = (flagged & target).sum()
    print(f"{name:<44} flagged {flagged.sum():>4}, right {right:>3} ({right / flagged.sum():.0%}), "
          f"found {right / target.sum():.0%}")


if __name__ == "__main__":
    print(truth.value_counts().to_string())
    print(f"Exception rate: {is_exception.mean():.1%}\n")
    print("FINDING DUPLICATES")
    score("Same PO, quantity and price", repeat_rule, is_duplicate)
    score("Same vendor and invoice number (digits only)", number_rule, is_duplicate)
    score("Repeat AND billed more than received", repeat_rule & running_rule, is_duplicate)
    score("Either of the last two", number_rule | (repeat_rule & running_rule), is_duplicate)
    print("\nFINDING ALL EXCEPTIONS")
    score("Match: price, or billed more than received", price_rule | running_rule, is_exception)
    score("Match plus simple repeat rule", price_rule | running_rule | repeat_rule, is_exception)
    score("Match plus invoice number rule", price_rule | running_rule | number_rule, is_exception)
    by_vendor = is_exception.groupby(check["vendor_id"]).agg(["sum", "size"]).sort_values("sum", ascending=False)
    top = by_vendor.head(20).sum()
    print(f"\n20 vendors with the most exceptions: {top['sum'] / is_exception.sum():.0%} of exceptions, "
          f"{top['size'] / N_INVOICES:.0%} of invoices")
