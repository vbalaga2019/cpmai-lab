"""
Day 6: make a SEALED final test batch (synthetic data).

Why: the "new batch" from 11_new_test_batch.py was meant to be scored once, but the rules were then
fixed against it (no-PO rule) and scripts 13, 14, 19 and 20 reused it. It is now a development batch.
This makes a third batch that nobody has looked at, and freezes the two contenders:
  - the match rules (notebooks/ap_match.py)
  - classifier v0.1 (models/classifier_v0.1.joblib)
It saves the questions and the answers in separate files, records a fingerprint (SHA-256) of every
file, and prints NO results, not even the exception rate. Commit the seal BEFORE opening it,
so git history proves the rules for opening came first.
Open it once with:  python notebooks/22_open_sealed_batch.py
    python notebooks/21_seal_final_batch.py
"""
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SEALED_SEED = 3141    # chosen before any result, never used before (Week 1 = 42, new batch = 2026)
DIAL = 0.0            # same conditions as the claim being tested: the Week 1 data

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sealed"
FROZEN = [ROOT / "notebooks" / "ap_match.py", ROOT / "models" / "classifier_v0.1.joblib"]


def fingerprint(path):
    """SHA-256 of a file: if a single byte changes, the fingerprint changes.
    Windows and Unix line endings count as the same, because git may switch them on checkout."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def refuse(reason):
    """Stop with one plain line and an error code, so an automated run still sees the stop.
    Not assert: Python skips asserts in optimized mode (python -O), which would break the seal."""
    sys.exit(f"REFUSED: {reason}")


def main():
    if OUT.exists():
        refuse("a sealed batch already exists. Making another would let you pick the one you like")

    # Build the batch exactly like the stress test does, in a temporary folder
    spec = importlib.util.spec_from_file_location("stress", ROOT / "notebooks" / "20_stress_the_verdict.py")
    stress = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stress)
    batch = stress.make_batch(SEALED_SEED, DIAL)

    # Questions and answers in separate files, so scoring never needs the answers until the end
    OUT.mkdir(parents=True)
    batch.drop(columns="is_exception").to_csv(OUT / "invoices.csv", index=False)
    batch[["invoice_id", "is_exception"]].to_csv(OUT / "answer_key.csv", index=False)

    manifest = {
        "sealed_on": date.today().isoformat(),
        "seed": SEALED_SEED,
        "realism_dial": DIAL,
        "invoices": len(batch),
        "files": {p.name: fingerprint(p) for p in [OUT / "invoices.csv", OUT / "answer_key.csv"]},
        "frozen_contenders": {str(p.relative_to(ROOT)).replace("\\", "/"): fingerprint(p) for p in FROZEN},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Sealed {len(batch):,} invoices in {OUT}. No results shown.")
    for name, digest in {**manifest["files"], **manifest["frozen_contenders"]}.items():
        print(f"   {name:<32} {digest[:16]}...")
    print("Next: read data/sealed/RULES.md, commit the seal, then run 22_open_sealed_batch.py once.")


if __name__ == "__main__":
    main()
