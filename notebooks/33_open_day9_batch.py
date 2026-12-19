"""
Track 3, Day 9: test the fixed Window 20 supplier report on the sealed batch, ONCE (synthetic data, practice only).

The rule, fixed on Day 8 (pm-artifacts/07-track-3-phase-1-2-gates.md, condition 7):
    list a supplier when 5 or more suspicious bills, and 20% or more, fall within its last 20 bills
The targets, unchanged since Day 7: find every overcharging supplier, 24% or less of the overcharge paid
before listing, 3% or less of honest suppliers wrongly listed.

Two steps:
    python notebooks/33_open_day9_batch.py           rehearsal: must reproduce the known training result exactly
    python notebooks/33_open_day9_batch.py --open    opens the sealed batch. Works once
Opening is refused if the batch was already opened, any sealed file changed, the rehearsal fails, or any
tracked file is uncommitted (so the rule, the targets and the prediction are on record first).
"""
from datetime import date
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys

import pandas as pd

from ap_match import match_rules

base = importlib.import_module("28_share_report_test")      # the scoring and the targets
window = importlib.import_module("29_window_test")          # the listing rule

# ---------- Fixed before the run ----------
WINDOW = 20
KNOWN_TRAINING = {"found": 48, "paid_pct": 24.1, "honest_listed": 8, "honest": 350}   # from LEARNINGS.md, Day 8

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ROOT / "data" / "day8_train"
SEALED = ROOT / "data" / "day8_sealed"
OPENED = SEALED / "opened.json"


def fingerprint(path):
    """SHA-256 of a file, line endings ignored (the same method that sealed the batch)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def list_suppliers(prepared_file):
    """The report itself. Sees only what AP would see: no answer key."""
    bills = pd.read_csv(prepared_file, parse_dates=["invoice_date"])
    bills["held"] = match_rules(bills)
    return bills, window.window_listing(bills, WINDOW)


def score(bills, listed_at, answers_folder, vendors_file):
    """Reads the answer key, and scores with the same function as Day 8."""
    bills = bills.merge(pd.read_csv(answers_folder / "answer_key.csv"), on="invoice_id", validate="one_to_one")
    suppliers = pd.read_csv(answers_folder / "suppliers_key.csv")
    sizes = pd.read_csv(vendors_file).set_index("vendor_id")["vendor_size"]
    return base.score(listed_at, bills, suppliers, sizes)


def show(r):
    paid, honest = r["gone"] / r["overpaid"], r["honest_listed"] / r["honest"]
    met = {"found": bool(r["found"] / r["of"] >= base.TARGETS["found"]), "paid": bool(paid <= base.TARGETS["gone"]),
           "honest": bool(honest <= base.TARGETS["honest"])}
    word = {True: "MET", False: "MISSED"}
    print(f"   found                {r['found']} of {r['of']} (partway starters {r['found_partway']} of {r['partway']})"
          f"   target all: {word[met['found']]}")
    print(f"   paid before listing  ${r['gone']:,.0f} of ${r['overpaid']:,.0f} ({paid:.1%})"
          f"   target 24% or less: {word[met['paid']]}")
    print(f"   honest listed        {r['honest_listed']} of {r['honest']} ({honest:.1%})"
          f"   target 3% or less: {word[met['honest']]}")
    print(f"   honest listed by size: {r['by_size']}")
    if len(r["missed"]):
        print("   missed suppliers:\n" + r["missed"].to_string(index=False))
    return met


def rehearse():
    """Same code path on the training batch. A bug must show up here, not on the one opening."""
    bills, listed_at = list_suppliers(TRAIN / "prepared.csv")
    r = score(bills, listed_at, TRAIN, TRAIN / "vendors.csv")
    print("REHEARSAL on the training batch")
    show(r)
    got = {"found": int(r["found"]), "paid_pct": round(float(r["gone"] / r["overpaid"]) * 100, 1),
           "honest_listed": r["honest_listed"], "honest": r["honest"]}
    if got != KNOWN_TRAINING:
        sys.exit(f"REFUSED: rehearsal gave {got}, expected {KNOWN_TRAINING}")
    print("   matches the Day 8 result exactly\n")


def check_seal():
    if OPENED.exists():
        sys.exit("REFUSED: already opened. Any further use is development, not a final test")
    manifest = json.loads((SEALED / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        if fingerprint(SEALED / name) != digest:
            sys.exit(f"REFUSED: {name} changed after sealing")
    print(f"SEAL INTACT: {len(manifest['files'])} files match their fingerprints from {manifest['sealed_on']}\n")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def main():
    check_seal()
    rehearse()
    if "--open" not in sys.argv:
        print("Sealed batch NOT opened. Add --open to open it, once.")
        return
    if git("status", "--porcelain"):
        sys.exit("REFUSED: uncommitted changes. Commit the rule and the prediction first")

    # The report lists its suppliers, and the opening is recorded, BEFORE any answer is read
    bills, listed_at = list_suppliers(SEALED / "prepared_questions.csv")
    record = {"opened_on": date.today().isoformat(), "code_commit": git("rev-parse", "HEAD"),
              "rule": f"Window {WINDOW}", "listed": {v: d.date().isoformat() for v, d in listed_at.items()}}
    OPENED.write_text(json.dumps(record, indent=2), encoding="utf-8")

    r = score(bills, listed_at, SEALED / "answers", SEALED / "vendors.csv")
    print(f"SEALED BATCH OPENED: {len(bills):,} invoices, {len(listed_at)} suppliers listed")
    met = show(r)
    print(f"   ALL TARGETS MET: {all(met.values())}")
    record["result"] = {"found": int(r["found"]), "of": r["of"], "found_partway": int(r["found_partway"]),
                        "partway": int(r["partway"]), "overpaid": round(float(r["overpaid"]), 2),
                        "paid_before_listing": round(float(r["gone"]), 2), "honest_listed": r["honest_listed"],
                        "honest": r["honest"], "honest_listed_by_size": r["by_size"], "targets_met": met,
                        "missed": json.loads(r["missed"].to_json(orient="records"))}
    OPENED.write_text(json.dumps(record, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
