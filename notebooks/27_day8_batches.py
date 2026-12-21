"""
Track 3, Day 8: make the two new batches with the APPROVED settings (synthetic data, practice only).

Settings approved by the sponsor on 2026-12-17, before any model work (pm-artifacts/07-track-3-data-requirements.md):
    overcharging suppliers     50 in the training batch, 20 in the sealed batch
    overcharged bills each     5 to 30, chosen at random
    overcharge rate            1.0% to 1.9%, one fixed rate per supplier
    start of overcharging      half start partway through the period
    honest suppliers           normal small price differences (unchanged generator)
    underlying invoices        new ones for each batch
    batch size                 20,000 invoices and 400 suppliers, every other count scaled by 4 (added 2026-12-17)
The other three harder problems (disguised duplicate, wrong PO, freight or unit error) are added as in
23_harder_batch.py, scaled by 4 so their rates stay the same.

Training batch: data/day8_train/   (may be looked at and used to build the practice model)
Sealed batch:   data/day8_sealed/  (questions and answers in separate files, fingerprinted, NO results printed;
                                    commit it before any model is trained, open it once on Day 9)
    python notebooks/27_day8_batches.py
"""
from datetime import date
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

# ---------- Choices fixed before the run ----------
SEEDS = {"train": 8101, "sealed": 8202}     # chosen now, never used before (42, 2026, 3141, 7, 100-109 are taken)
OVERCHARGERS = {"train": 50, "sealed": 20}  # approved
BILLS = (5, 30)                             # approved: overcharged bills per supplier
RATE = (0.010, 0.019)                       # approved: one fixed rate per supplier, always under the 2% tolerance
PARTWAY_SHARE = 0.5                         # approved: half start partway through
PARTWAY_START = (0.25, 0.75)                # [Judgment] "partway" = between a quarter and three quarters through
MIN_PRICE = 5                               # as in 23_harder_batch.py: cents would distort a 1% rate
SCALE = 4                                   # approved: 20,000 invoices instead of 5,000
OTHER_EACH = 100 * SCALE                    # disguised duplicates, wrong POs, freight or unit errors: 400 each

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = ROOT / "notebooks"
OUT = {"train": ROOT / "data" / "day8_train", "sealed": ROOT / "data" / "day8_sealed"}
SCRIPTS = ["01_generate_data.py", "02_generate_holds.py", "05_prepare.py"]
RAW_FILES = ["vendors", "invoices", "purchase_orders", "goods_receipts", "late_receipts", "answer_key"]

# Exact text changed in the generator, each line checked to appear once, so a silent mismatch cannot happen
GENERATOR_CHANGES = {
    "N_VENDORS = 100": "N_VENDORS = 400",
    "N_INVOICES = 5000": "N_INVOICES = 20000",
    "N_PRICE = 475 ": "N_PRICE = 1900 ",
    "N_SHORT = 385 ": "N_SHORT = 1540 ",
    "N_DUPLICATE = 40 ": "N_DUPLICATE = 160 ",
    # 400 unique fictional names: the 100 usual ones, each in 4 regions
    'names = [f"{a} {b} (Fictional)" for a in first for b in second]':
        'names = [f"{a} {b} {r} (Fictional)" for r in ["North", "South", "East", "West"] for a in first for b in second]',
}

harder = importlib.import_module("23_harder_batch")   # its disguise() and the A, B, C problems
prepare = harder.prepare


def base_batch(seed, folder):
    """Run generate, holds and prepare with a new seed and the bigger size, in a temporary folder."""
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "notebooks").mkdir()
        (work / "data").mkdir()
        shutil.copy(NOTEBOOKS / "ap_match.py", work / "notebooks")
        for name in SCRIPTS:
            code = (NOTEBOOKS / name).read_text(encoding="utf-8")
            changes = {"SEED = 42": f"SEED = {seed}"}
            if name == "01_generate_data.py":
                changes.update(GENERATOR_CHANGES)
            for old, new in changes.items():
                if code.count(old) != 1:
                    sys.exit(f"STOP: expected '{old}' once in {name}")
                code = code.replace(old, new)
            (work / "notebooks" / name).write_text(code, encoding="utf-8")
            subprocess.run([sys.executable, str(work / "notebooks" / name)], check=True, stdout=subprocess.DEVNULL)
        folder.mkdir(parents=True)
        for name in RAW_FILES:
            shutil.copy(work / "data" / f"{name}.csv", folder / f"{name}.csv")


def load(folder):
    """Each invoice joined to its PO, supplier size and true cause, in date order (as 14_messy_invoices.load_batch)."""
    df = (pd.read_csv(folder / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
          .merge(pd.read_csv(folder / "purchase_orders.csv", parse_dates=["po_date"]).drop(columns="vendor_id"),
                 on="po_number", validate="many_to_one")
          .merge(pd.read_csv(folder / "vendors.csv")[["vendor_id", "vendor_size"]], on="vendor_id", validate="many_to_one")
          .merge(pd.read_csv(folder / "answer_key.csv"), on="invoice_id", validate="one_to_one")
          .sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True))
    df["hold_date"] = pd.NaT     # the pipeline expects it; nothing here uses it
    receipts = pd.concat([pd.read_csv(folder / f, parse_dates=["receipt_date"])
                          for f in ["goods_receipts.csv", "late_receipts.csv"]], ignore_index=True)
    return df, receipts


def add_overchargers(df, rng, how_many):
    """D, with the approved settings. Returns the changed invoices and one row per overcharging supplier.
    Suppliers are tried in random order; one without enough bills after its start date is skipped."""
    df = df.copy()
    partway = rng.permutation([True] * int(how_many * PARTWAY_SHARE) + [False] * (how_many - int(how_many * PARTWAY_SHARE)))
    counts = rng.integers(BILLS[0], BILLS[1] + 1, how_many)
    first, last = df["invoice_date"].min(), df["invoice_date"].max()
    able = (df["true_cause"] == "clean") & (df["po_unit_price"] >= MIN_PRICE)
    plan, skipped = [], 0
    for vendor in rng.permutation(sorted(df["vendor_id"].unique())):
        k = len(plan)
        if k == how_many:
            break
        start = first + (last - first) * rng.uniform(*PARTWAY_START) if partway[k] else first
        rows = df.index[able & (df["vendor_id"] == vendor) & (df["invoice_date"] >= start)]
        if len(rows) < counts[k]:
            skipped += 1
            continue
        chosen = rng.choice(rows, counts[k], replace=False)
        rate = rng.uniform(*RATE)
        df.loc[chosen, "invoice_unit_price"] = (df.loc[chosen, "po_unit_price"] * (1 + rate)).round(2)
        df.loc[chosen, "true_cause"] = "steady_overcharge"
        plan.append({"vendor_id": vendor, "overcharged_bills": int(counts[k]), "rate_pct": round(rate * 100, 2),
                     "starts_partway": bool(partway[k]), "planned_start": start.date().isoformat()})
    if len(plan) < how_many:
        sys.exit(f"STOP: only {len(plan)} of {how_many} suppliers had enough bills. Settings do not fit this batch")
    return df, pd.DataFrame(plan), skipped


def add_other_problems(df, rng):
    """A, B and C exactly as in 23_harder_batch.py, at 400 each. D is already in place, so it is skipped there."""
    return harder.add_problems(df, rng, each=OTHER_EACH, steady=False)


def fingerprint(path):
    """SHA-256 of a file, line endings ignored (as in 21_seal_final_batch.py)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def make(name):
    folder = OUT[name]
    if folder.exists():
        sys.exit(f"REFUSED: {folder.relative_to(ROOT)} already exists. Making another would let you pick the one you like")
    rng = np.random.default_rng(SEEDS[name])
    base_batch(SEEDS[name], folder)
    df, receipts = load(folder)
    df, suppliers, skipped = add_overchargers(df, rng, OVERCHARGERS[name])
    df = add_other_problems(df, rng)

    ready = prepare.add_features(df.copy(), receipts)
    questions = df[["invoice_id", "invoice_number", "vendor_id", "po_number", "invoice_date", "invoice_quantity",
                    "invoice_unit_price", "invoice_amount"]]
    answers = df[["invoice_id", "true_cause", "detail", "overpaid"]]
    questions.to_csv(folder / "invoices.csv", index=False)      # replaces the base batch's invoices
    (folder / "answer_key.csv").unlink()                         # the base answers no longer apply
    if name == "train":
        answers.to_csv(folder / "answer_key.csv", index=False)
        suppliers.to_csv(folder / "suppliers_key.csv", index=False)
        ready[prepare.REFERENCE + prepare.FEATURES + [prepare.TARGET]].to_csv(folder / "prepared.csv", index=False)
        return df, suppliers, skipped

    # Sealed: answers in their own folder, the target left out of the prepared file, and fingerprints for all
    (folder / "answers").mkdir()
    answers.to_csv(folder / "answers" / "answer_key.csv", index=False)
    suppliers.to_csv(folder / "answers" / "suppliers_key.csv", index=False)
    ready[prepare.REFERENCE + prepare.FEATURES].to_csv(folder / "prepared_questions.csv", index=False)
    files = sorted(p for p in folder.rglob("*.csv"))
    manifest = {"sealed_on": date.today().isoformat(), "seed": SEEDS[name], "invoices": len(df),
                "settings": "pm-artifacts/07-track-3-data-requirements.md, approved 2026-12-17",
                "files": {p.relative_to(folder).as_posix(): fingerprint(p) for p in files}}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return None


def main():
    df, suppliers, skipped = make("train")
    # Checks that the approved settings were applied. These describe the batch, not any test result
    steady = df[df["true_cause"] == "steady_overcharge"]
    print(f"Training batch: {len(df):,} invoices, {df['vendor_id'].nunique()} suppliers, saved to data/day8_train/")
    print(f"   overcharging suppliers: {len(suppliers)} (skipped {skipped} without enough bills)")
    print(f"   overcharged bills each: {suppliers['overcharged_bills'].min()} to {suppliers['overcharged_bills'].max()}, "
          f"{len(steady):,} in all ({len(steady) / len(df):.1%} of invoices)")
    print(f"   rate: {suppliers['rate_pct'].min()}% to {suppliers['rate_pct'].max()}%; "
          f"start partway: {suppliers['starts_partway'].sum()} of {len(suppliers)}")
    print("   other problems:", df["true_cause"].value_counts().drop(["clean", "steady_overcharge"]).to_dict())

    if "--train-only" in sys.argv:       # a rebuild: the sealed batch already exists and must never be made again
        return
    make("sealed")
    print("\nSealed batch saved to data/day8_sealed/. No results printed. Commit it before any model is trained.")


if __name__ == "__main__":
    main()
