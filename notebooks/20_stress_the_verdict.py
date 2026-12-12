"""
Day 6: does "the rules beat every model" survive when the data stops favoring the rules? (synthetic data)

In the Week 1 data, every price exception is 3-15% over the PO and every clean bill is within 1.5%,
so the 2% match rule could not lose. This turns the realism dial PRICE_OVERLAP in 01_generate_data.py:
  0.00  Week 1 data, the rule cannot lose
  0.10  10% of price exceptions are small overcharges under 2%, and as many clean bills carry
        an agreed price rise that was never put on the PO
  0.25, 0.50  more of the same
At each level it builds a training batch (seed 42) and a separate test batch (seed 2026), trains both
models from 12_classifier.py on the first, and scores them and the match rules on the second.
Everything runs in a temporary folder: data/ and models/ are never touched.
    python notebooks/20_stress_the_verdict.py
"""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pandas as pd
from sklearn.base import clone

LEVELS = [0.0, 0.10, 0.25, 0.50]     # chosen before any run
TRAIN_SEED, TEST_SEED = 42, 2026     # the same seeds as Week 1 and the new batch
SCRIPTS = ["01_generate_data.py", "02_generate_holds.py", "05_prepare.py"]
NOTEBOOKS = Path(__file__).resolve().parent

# Reuse the exact rules, features and models from 12_classifier.py, so nothing drifts
spec = importlib.util.spec_from_file_location("clf", NOTEBOOKS / "12_classifier.py")
clf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clf)


def make_batch(seed, overlap):
    """Run generate, holds and prepare in a temporary folder. Return all 5,000 prepared invoices."""
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work / "notebooks").mkdir()
        (work / "data").mkdir()
        shutil.copy(NOTEBOOKS / "ap_match.py", work / "notebooks")   # the shared match rules
        for name in SCRIPTS:
            code = (NOTEBOOKS / name).read_text(encoding="utf-8")
            assert code.count("SEED = 42") == 1, f"Expected one seed setting in {name}"
            code = code.replace("SEED = 42", f"SEED = {seed}")
            if name == "01_generate_data.py":
                assert code.count("PRICE_OVERLAP = 0.0\n") == 1, "Expected one dial setting"
                code = code.replace("PRICE_OVERLAP = 0.0\n", f"PRICE_OVERLAP = {overlap}\n")
            (work / "notebooks" / name).write_text(code, encoding="utf-8")
            # check=True stops here if a script finds a problem in the data
            subprocess.run([sys.executable, str(work / "notebooks" / name)], check=True, stdout=subprocess.DEVNULL)
        # The random split is only a shuffle, so its two files together hold all 5,000 invoices
        parts = [pd.read_csv(work / "data" / "prepared" / f"{n}.csv") for n in ["train", "test"]]
        return pd.concat(parts).sort_values("invoice_id").reset_index(drop=True)


def main():
    rows = []
    for overlap in LEVELS:
        train, test = make_batch(TRAIN_SEED, overlap), make_batch(TEST_SEED, overlap)
        real = test[clf.TARGET] == 1
        flags = {"Match rules": clf.match_rules(test)}
        for name, model in clf.MODELS.items():
            fitted = clone(model).fit(train[clf.FEATURES], train[clf.TARGET])   # fresh copy at each level
            flags[name] = pd.Series(fitted.predict(test[clf.FEATURES]) == 1, index=test.index)
        for name, flagged in flags.items():
            missed, false_alarms = clf.count_mistakes(real, flagged)
            rows.append({"overlap": f"{overlap:.0%}", "who": name, "missed": missed,
                         "false alarms": false_alarms, "total mistakes": missed + false_alarms})
        print(f"   done: overlap {overlap:.0%}, {int(real.sum())} real exceptions in the test batch")

    table = pd.DataFrame(rows).set_index(["overlap", "who"])
    print("\nSAME TEST BATCH FOR ALL THREE AT EACH LEVEL (5,000 invoices)\n")
    print(table.to_string())
    print("\nFewest total mistakes at each level:")
    for overlap, part in table.groupby(level="overlap", sort=False):
        best = part["total mistakes"].min()
        winners = [who for (_, who), n in part["total mistakes"].items() if n == best]
        print(f"   {overlap:>4}: {' and '.join(winners)} ({best})")


if __name__ == "__main__":
    main()
