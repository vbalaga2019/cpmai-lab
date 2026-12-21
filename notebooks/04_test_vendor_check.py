"""
Step 4c: does the look-alike vendor check actually work? (synthetic data)

The real data has no look-alike vendor names, so a PASS proves nothing.
This copies the data to a scratch folder, plants two look-alikes, and runs
04_data_quality.py on the copy. The real data/ folder is not touched.
    python notebooks/04_test_vendor_check.py SCRATCH_FOLDER
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
folder = Path(sys.argv[1]) / "vendor_lookalikes"
shutil.copytree(ROOT / "data", folder, dirs_exist_ok=True)

# Plant two problems an AP clerk would recognize (expected: 2 pairs found)
vendors = pd.read_csv(folder / "vendors.csv")
planted = {"V002": "FALCON COMPANY, Inc. (Fictional)",   # case and "Inc" differ from V001 Falcon Company
           "V005": "Falcon Groop (Fictional)"}           # typo of V003 Falcon Group
for vendor_id, name in planted.items():
    print(f"Planted: {vendor_id} renamed to {name}", flush=True)
    vendors.loc[vendors["vendor_id"] == vendor_id, "vendor_name"] = name
vendors.to_csv(folder / "vendors.csv", index=False)

print(flush=True)
subprocess.run([sys.executable, str(ROOT / "notebooks" / "04_data_quality.py"), str(folder)], check=True)
