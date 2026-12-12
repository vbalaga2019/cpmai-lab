"""
Phase IV: make a second, unseen batch of invoices for the final test (synthetic data).

The Day 4 test has already been used, so it cannot give a fair final score.
This runs the same three scripts (generate, holds, prepare) with a different random seed, in a
temporary folder, so the original files in data/ are never touched.
Output goes to data/new_batch/.
    python notebooks/11_new_test_batch.py
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

NEW_SEED = 2026     # chosen before looking at any result, and not changed afterwards
SCRIPTS = ["01_generate_data.py", "02_generate_holds.py", "05_prepare.py"]

NOTEBOOKS = Path(__file__).resolve().parent
OUT = NOTEBOOKS.parent / "data" / "new_batch"

with tempfile.TemporaryDirectory() as temp:
    # The scripts save to "data", next to their own folder. A copy in temp therefore saves in temp
    work = Path(temp)
    (work / "notebooks").mkdir()
    (work / "data").mkdir()
    shutil.copy(NOTEBOOKS / "ap_match.py", work / "notebooks")   # the shared match rules
    for name in SCRIPTS:
        code = (NOTEBOOKS / name).read_text(encoding="utf-8")
        assert code.count("SEED = 42") == 1, f"Expected one seed setting in {name}"
        (work / "notebooks" / name).write_text(code.replace("SEED = 42", f"SEED = {NEW_SEED}"), encoding="utf-8")
        # check=True stops here if a script finds a problem in the data
        subprocess.run([sys.executable, str(work / "notebooks" / name)], check=True, stdout=subprocess.DEVNULL)

    # The random split is only a shuffle, so its two files together hold all 5,000 invoices
    parts = [pd.read_csv(work / "data" / "prepared" / f"{name}.csv") for name in ["train", "test"]]
    prepared = pd.concat(parts).sort_values("invoice_id")

    OUT.mkdir(exist_ok=True)
    for name in ["invoices", "purchase_orders", "goods_receipts", "late_receipts", "answer_key"]:
        shutil.copy(work / "data" / f"{name}.csv", OUT / f"{name}.csv")
    prepared.to_csv(OUT / "prepared.csv", index=False)

print(f"New batch: {len(prepared):,} invoices, {prepared['is_exception'].mean():.1%} exceptions, saved to {OUT}")
