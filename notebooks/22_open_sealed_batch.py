"""
Day 6: open the sealed final test batch ONCE, and score the frozen rules and model (synthetic data).

Refuses to run if:
  - the batch was already opened (data/sealed/opened.json exists)
  - any sealed file, the rules (ap_match.py) or the model changed since the seal
The decision rule was written in data/sealed/RULES.md before opening, and is applied here as written.
    python notebooks/22_open_sealed_batch.py
"""
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEALED = ROOT / "data" / "sealed"


def fingerprint(path):
    """SHA-256 of a file: if a single byte changes, the fingerprint changes.
    Windows and Unix line endings count as the same, because git may switch them on checkout."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def refuse(reason):
    """Stop with one plain line and an error code, so an automated run still sees the stop.
    Not assert: Python skips asserts in optimized mode (python -O), which would break the seal."""
    sys.exit(f"REFUSED: {reason}")


def main():
    # ---------- 1. Is it still sealed, and is everything exactly as frozen? ----------
    if (SEALED / "opened.json").exists():
        refuse("already opened. Any further use is development, not a final test")
    manifest = json.loads((SEALED / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        if fingerprint(SEALED / name) != digest:
            refuse(f"{name} changed after sealing")
    for name, digest in manifest["frozen_contenders"].items():
        if fingerprint(ROOT / name) != digest:
            refuse(f"{name} changed after sealing: it needs a new sealed batch")

    # ---------- 2. Flag with the frozen contenders, BEFORE reading the answers ----------
    spec = importlib.util.spec_from_file_location("clf", ROOT / "notebooks" / "12_classifier.py")
    clf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(clf)
    invoices = pd.read_csv(SEALED / "invoices.csv")
    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")
    flags = {"Match rules": clf.match_rules(invoices),
             "Classifier v0.1": pd.Series(model.predict(invoices[clf.FEATURES]) == 1, index=invoices.index)}

    # ---------- 3. Now read the answers and score, once ----------
    answers = invoices[["invoice_id"]].merge(pd.read_csv(SEALED / "answer_key.csv"), on="invoice_id")
    real = answers["is_exception"] == 1
    result = {}
    for name, flagged in flags.items():
        missed, false_alarms = clf.count_mistakes(real, flagged)
        result[name] = {"missed": missed, "false_alarms": false_alarms}

    # ---------- 4. The decision rule from RULES.md, applied as written ----------
    r, m = result["Match rules"], result["Classifier v0.1"]
    model_wins = m["missed"] < r["missed"] and m["false_alarms"] <= r["false_alarms"]
    decision = "Replace the rules with classifier v0.1" if model_wins else "Keep the match rules"

    record = {"opened_on": date.today().isoformat(), "invoices": len(answers),
              "real_exceptions": int(real.sum()), "result": result, "decision": decision}
    (SEALED / "opened.json").write_text(json.dumps(record, indent=2), encoding="utf-8")   # the seal is now broken

    print(f"SEALED BATCH OPENED: {len(answers):,} invoices, {int(real.sum())} real exceptions\n")
    for name, s in result.items():
        print(f"   {name:<16} missed {s['missed']:>3}, false alarms {s['false_alarms']:>3}")
    print(f"   Invoices where the two disagree: {int((flags['Match rules'] != flags['Classifier v0.1']).sum())}")
    print(f"\nDecision (rule fixed before opening): {decision}")


if __name__ == "__main__":
    main()
