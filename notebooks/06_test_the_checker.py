"""
Step 6: does the Phase II checker notice bad data? (synthetic data)

Makes six copies of the data in a scratch folder, each with ONE kind of data
quality problem in 20 holds, runs 05_data_feasibility.py on each, and shows
what changed compared with the clean run. The real data/ folder is not touched.
    python notebooks/06_test_the_checker.py SCRATCH_FOLDER
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(sys.argv[1])
CHECKER = ROOT / "notebooks" / "05_data_feasibility.py"
N_BAD = 20          # holds damaged in each test
SEED = 7


def damage_accuracy(h):      # clerk logged the chase, but the record says no action
    rows = h[h["action_recorded"] == "Yes"].sample(N_BAD, random_state=SEED).index
    h.loc[rows, "action_recorded"] = "No"
    return h


def damage_consistency(h):   # same hold reason spelled two ways
    rows = h[h["hold_reason"] == "QTY RECEIVED"].sample(N_BAD, random_state=SEED).index
    h.loc[rows, "hold_reason"] = "QTY RCVD"
    return h


def damage_validity(h):      # a hold reason that is not on the allowed list
    rows = h.sample(N_BAD, random_state=SEED).index
    h.loc[rows, "hold_reason"] = "XYZ"
    return h


def damage_completeness(h):  # action field left blank
    rows = h.sample(N_BAD, random_state=SEED).index
    h.loc[rows, "action_recorded"] = None
    return h


def damage_timeliness(h):    # release date keyed before the hold date
    rows = h.sample(N_BAD, random_state=SEED).index
    h.loc[rows, "release_date"] = (pd.to_datetime(h.loc[rows, "hold_date"])
                                   - pd.Timedelta(days=2)).dt.strftime("%Y-%m-%d")
    return h


def damage_uniqueness(h):    # the same holds loaded twice
    return pd.concat([h, h.sample(N_BAD, random_state=SEED)], ignore_index=True)


TESTS = {"clean": None, "accuracy": damage_accuracy, "consistency": damage_consistency,
         "validity": damage_validity, "completeness": damage_completeness,
         "timeliness": damage_timeliness, "uniqueness": damage_uniqueness}

outputs = {}
for name, damage in TESTS.items():
    folder = SCRATCH / name
    shutil.copytree(ROOT / "data", folder, dirs_exist_ok=True)
    if damage:
        holds = pd.read_csv(ROOT / "data" / "hold_history.csv")
        damage(holds).to_csv(folder / "hold_history.csv", index=False)
    run = subprocess.run([sys.executable, str(CHECKER), str(folder)], capture_output=True, text=True)
    crash = run.stderr.strip().splitlines()[-1:] if run.returncode else []   # last error line, if any
    outputs[name] = run.stdout + (f"\n   CRASHED: {crash[0]}" if crash else "")

# Show only the lines that differ from the clean run
clean = outputs["clean"].splitlines()
for name, text in outputs.items():
    if name == "clean":
        continue
    changed = [line for line in text.splitlines() if line not in clean]
    print(f"===== {name.upper()}: {len(changed)} lines differ from the clean run")
    print("\n".join(changed) if changed else "   (output identical: problem invisible)")
    print()
