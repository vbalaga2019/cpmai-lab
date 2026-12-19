"""
Day 9: does the current model still work next quarter, when the business has changed? (synthetic data)

Makes a "next quarter" of 2,000 invoices with three changes, then scores it with the UNCHANGED model
(classifier v0.1) at the UNCHANGED threshold (0.10), next to the test set:
    1  20 new vendors appear, beside the 100 the model learned from
    2  freight is billed as a separate line. The extract passes on only the invoice total, so total / quantity
       looks slightly above the PO price. The bill is correct: freight never makes an invoice an exception
    3  the exception rate rises from 18% to 25%, with the same mix of causes
The test set is data/new_batch/, the 5,000 invoices used to choose the threshold (08_evaluate.py).
data/prepared/test.csv is not used, because the final model was trained on it (12_classifier.py).

Output goes to data/next_quarter/. The true cause is saved ONLY in answer_key.csv, as on Day 1.
Run after 12_classifier.py:
    python notebooks/09_drift.py
"""
from pathlib import Path
import importlib
import shutil
import subprocess
import sys
import tempfile

import joblib
import numpy as np
import pandas as pd

from ap_match import match_rules

# ---------- Choices fixed before the run ----------
SEED = 909                       # never used before
THRESHOLD = 0.10                 # chosen on Day 7
N_INVOICES = 2000
NEW_VENDORS = 20
CAUSES = {"N_PRICE": 264, "N_SHORT": 214, "N_DUPLICATE": 22}     # 500 = 25%, same mix as before (475 : 385 : 40)
FREIGHT_SHARE = 0.30             # [Judgment] share of invoices with a freight line
FREIGHT_ADDS = (0.005, 0.04)     # [Judgment] freight is 0.5% to 4% of the goods value

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS, DATA = ROOT / "notebooks", ROOT / "data"
OUT = DATA / "next_quarter"
RAW_FILES = ["vendors", "purchase_orders", "goods_receipts", "late_receipts", "invoices", "answer_key"]

prepare = importlib.import_module("05_prepare")
evaluate = importlib.import_module("08_evaluate")       # the Day 7 prices, so savings mean the same thing
FEATURES = evaluate.FEATURES

# Exact text changed in the Day 1 generator. Each must appear once, so a silent mismatch cannot happen
GENERATOR_CHANGES = {
    "SEED = 42": f"SEED = {SEED}",
    "N_VENDORS = 100": f"N_VENDORS = {100 + NEW_VENDORS}",
    "N_INVOICES = 5000": f"N_INVOICES = {N_INVOICES}",
    "N_PRICE = 475 ": f"N_PRICE = {CAUSES['N_PRICE']} ",
    "N_SHORT = 385 ": f"N_SHORT = {CAUSES['N_SHORT']} ",
    "N_DUPLICATE = 40 ": f"N_DUPLICATE = {CAUSES['N_DUPLICATE']} ",
    "is_exception.mean() <= 0.20": "is_exception.mean() <= 0.25",
    # POs raised April to June 2026, after the model's training data
    'pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365,':
        'pd.Timestamp("2026-04-01") + pd.to_timedelta(rng.integers(0, 91,',
    '"2025-12-25", "2026-01-01"]': '"2025-12-25", "2026-01-01", "2026-05-25", "2026-07-03", "2026-09-07"]',
    # More names than vendors, so every new vendor has its own
    'names = [f"{a} {b} (Fictional)" for a in first for b in second]':
        'names = [f"{a} {b} {r} (Fictional)" for r in ["North", "South"] for a in first for b in second]',
    # Keep the 100 known vendors exactly as they were; only V101 to V120 are new
    "# ---------- 2. Purchase orders (one line each) ----------":
        'vendors = pd.concat([pd.read_csv(DATA / "known_vendors.csv"), vendors.iloc[100:]], ignore_index=True)',
}


def generate():
    """Run the Day 1 and Day 2 generators with the changes above, in a temporary folder."""
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "notebooks").mkdir()
        (work / "data").mkdir()
        shutil.copy(NOTEBOOKS / "ap_match.py", work / "notebooks")
        shutil.copy(DATA / "vendors.csv", work / "data" / "known_vendors.csv")
        for name, changes in {"01_generate_data.py": GENERATOR_CHANGES,
                              "02_generate_holds.py": {"SEED = 42": f"SEED = {SEED}"}}.items():
            code = (NOTEBOOKS / name).read_text(encoding="utf-8")
            for old, new in changes.items():
                if code.count(old) != 1:
                    sys.exit(f"STOP: expected '{old}' once in {name}")
                code = code.replace(old, new)
            (work / "notebooks" / name).write_text(code, encoding="utf-8")
            subprocess.run([sys.executable, str(work / "notebooks" / name)], check=True, stdout=subprocess.DEVNULL)
        return {f: pd.read_csv(work / "data" / f"{f}.csv", dtype={"invoice_number": str}) for f in RAW_FILES}


def add_freight(invoices):
    """Add a freight line to some invoices. The unit price on the bill stays correct; only the total grows."""
    rng = np.random.default_rng(SEED)
    invoices = invoices.copy()
    rate = np.where(rng.random(len(invoices)) < FREIGHT_SHARE, rng.uniform(*FREIGHT_ADDS, len(invoices)), 0)
    # A bill sent twice carries the same freight both times
    same_bill = ["po_number", "invoice_quantity", "invoice_unit_price"]
    rate = invoices.assign(rate=rate).groupby(same_bill)["rate"].transform("first")
    invoices["freight_amount"] = (invoices["invoice_amount"] * rate).round(2)
    invoices["invoice_amount"] = (invoices["invoice_amount"] + invoices["freight_amount"]).round(2)
    return invoices


def build_features(raw):
    """The Day 4 pipeline. It sees what the extract sends: price = invoice total / quantity."""
    df = (raw["invoices"].merge(raw["purchase_orders"].drop(columns="vendor_id"), on="po_number", validate="many_to_one")
          .merge(raw["vendors"][["vendor_id", "vendor_size"]], on="vendor_id", validate="many_to_one"))
    assert len(df) == N_INVOICES, "An invoice was lost or repeated in a join"
    for column in ["invoice_date", "po_date"]:
        df[column] = pd.to_datetime(df[column])
    df = df.sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True)
    has_freight = df["freight_amount"] > 0
    df["invoice_unit_price"] = df["invoice_unit_price"].where(~has_freight, df["invoice_amount"] / df["invoice_quantity"])
    # The pipeline expects these two. The model uses neither, and no answer is read here
    df["hold_date"], df[prepare.TARGET] = pd.NaT, 0
    receipts = pd.concat([raw["goods_receipts"], raw["late_receipts"]], ignore_index=True)
    receipts["receipt_date"] = pd.to_datetime(receipts["receipt_date"])
    ready = prepare.add_features(df, receipts).drop(columns=prepare.TARGET)
    return ready.sort_values("invoice_id").reset_index(drop=True)


def score(real, held, rules_held):
    """Recall, false alarms and dollars, with the Day 7 prices, scaled to 60,000 invoices a year."""
    c = evaluate.cells(real, held)
    scale = evaluate.cfg["annual_invoices"] / len(real)
    cost = evaluate.yearly_cost(c, scale)
    today = evaluate.yearly_cost(evaluate.cells(real, rules_held), scale)
    return {"Invoices": f"{len(real):,}", "Real exceptions": f"{real.sum():,} ({real.mean():.0%})",
            "Invoices held": f"{held.sum():,} ({held.mean():.1%})",
            "Recall": f"{c['caught']} of {real.sum()} ({c['caught'] / real.sum():.1%})",
            "False alarms": f"{c['false_alarm']} of {(~real).sum():,} good ({c['false_alarm'] / (~real).sum():.1%})",
            "Precision": f"{c['caught'] / held.sum():.1%}",
            "False alarms a year": f"{c['false_alarm'] * scale:,.0f}",
            "Cost a year, model": f"${cost:,.0f}", "Cost a year, rules": f"${today:,.0f}",
            "Net savings a year": f"${today - cost - evaluate.RUNNING_COST:,.0f}"}


def main():
    # ---------- 1. Make next quarter and save it. The cause goes ONLY in the answer key ----------
    raw = generate()
    raw["invoices"] = add_freight(raw["invoices"])
    ready = build_features(raw)
    OUT.mkdir(exist_ok=True)
    for name, table in raw.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
    ready.to_csv(OUT / "prepared.csv", index=False)

    # ---------- 2. The unchanged model decides BEFORE any answer is read ----------
    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")
    old = pd.read_csv(DATA / "new_batch" / "prepared.csv")
    new = pd.read_csv(OUT / "prepared.csv")
    held = {name: pd.Series(model.predict_proba(df[FEATURES])[:, 1] >= THRESHOLD)
            for name, df in {"old": old, "new": new}.items()}

    # ---------- 3. Check the batch is what was asked for ----------
    key = new[["invoice_id"]].merge(pd.read_csv(OUT / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    real = key["true_cause"] != "clean"
    freight = new[["invoice_id"]].merge(raw["invoices"], on="invoice_id")["freight_amount"] > 0
    is_new = ~new["vendor_id"].isin(pd.read_csv(DATA / "vendors.csv")["vendor_id"])
    assert len(new) == N_INVOICES and real.mean() == 0.25, "Expected 2,000 invoices with 25% exceptions"
    assert new.loc[is_new, "vendor_id"].nunique() == NEW_VENDORS, "Not every new vendor sent an invoice"
    assert not {"true_cause", prepare.TARGET} & (set(new) | set(raw["invoices"])), "The answer leaked into the data"
    print(f"Next quarter: {len(new):,} invoices, {real.mean():.0%} exceptions, saved to {OUT.relative_to(ROOT)}")
    print(f"   {is_new.sum()} invoices from {NEW_VENDORS} new vendors, {freight.sum()} with a freight line\n")

    # ---------- 4. Compare ----------
    table = pd.DataFrame({
        "Test set": score(old["is_exception"] == 1, held["old"], match_rules(old)),
        "Next quarter": score(real, held["new"], match_rules(new))})
    print(f"CLASSIFIER v0.1 AT THRESHOLD {THRESHOLD:.2f} (dollars are estimates, savings are against the match rules)")
    print(table.to_string())

    # ---------- 5. Which change did it? ----------
    print("\nNEXT QUARTER, SPLIT BY WHAT CHANGED")
    groups = {"Known vendor, no freight": ~is_new & ~freight, "New vendor, no freight": is_new & ~freight,
              "Known vendor, freight": ~is_new & freight, "New vendor, freight": is_new & freight}
    print(pd.DataFrame([{"": name, "invoices": g.sum(), "caught": f"{(g & real & held['new']).sum()} of {(g & real).sum()}",
                         "false alarms": f"{(g & ~real & held['new']).sum()} of {(g & ~real).sum()}"}
                        for name, g in groups.items()]).to_string(index=False))


if __name__ == "__main__":
    main()
