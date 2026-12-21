"""
Rebuild the whole lab with one command, from raw data to monitoring (synthetic data only).

    python run_all.py            delete the generated files, then run every step in order
    python run_all.py --list     show the steps and what is left out, and run nothing

Each step prints one line. The full output goes to run_all.log. The run stops at the first step that fails.

Some files are EVIDENCE: a person's answers, Claude's saved answers, sealed tests, past logs. They cannot be made
again, so this script never deletes them, and it checks at the end that not one of them changed.
"""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "run_all.log"

# ---------- The steps, in the order they need each other (not always the order of their numbers) ----------
STAGES = [
    ("1. Raw data", [
        "notebooks/01_generate_data.py",
        "notebooks/02_generate_holds.py",
        "notebooks/04_make_dirty_invoices.py"]),
    ("2. Baseline and data quality", [
        "notebooks/02_baseline.py",
        "notebooks/03_rules_benchmark.py",
        "notebooks/03_review_quantity_holds.py",
        "notebooks/04_baseline_cost.py",
        "notebooks/04_data_quality.py",
        "notebooks/04_data_quality.py data/invoices_dirty.csv",
        "notebooks/04_test_vendor_check.py {temp}",
        "notebooks/05_data_feasibility.py",
        "notebooks/06_test_the_checker.py {temp}",
        "notebooks/07_label_agreement.py"]),
    ("3. Data preparation", [
        "notebooks/05_prepare.py",
        "notebooks/08_feature_test.py",
        "notebooks/09_exception_features.py",
        "notebooks/11_new_test_batch.py"]),
    ("4. Models", [
        "notebooks/10_simple_model.py",
        "notebooks/12_classifier.py",                    # saves the model that later steps load
        "notebooks/06_model_v01.py",
        "notebooks/07_llm_compare.py",
        "notebooks/13_llm_comparison.py --saved-only",   # scores the saved answers, never calls Claude
        "notebooks/14_messy_invoices.py"]),
    ("5. Assistant business case", [
        "notebooks/15_exception_work_time.py",
        "notebooks/16_free_alternatives.py",
        "notebooks/17_ai_assistant_savings.py",
        "notebooks/18_assistant_business_case.py"]),
    ("6. Evaluation", [
        "notebooks/08_evaluate.py",
        "notebooks/19_model_scorecard.py",
        "notebooks/20_stress_the_verdict.py"]),
    ("7. Supplier overcharges (track 3)", [
        "notebooks/23_harder_batch.py",
        "notebooks/24_supplier_report.py",
        "notebooks/25_speed_test.py",
        "notebooks/26_vendor_fairness.py",
        "notebooks/27_day8_batches.py --train-only",     # the sealed batch is never made again
        "notebooks/28_share_report_test.py",
        "notebooks/29_window_test.py",
        "notebooks/30_practice_model.py",
        "notebooks/34_new_vendor_simulation.py",
        "notebooks/36_fairness_limit.py",
        "notebooks/38_explain_listings.py"]),            # reads the opened sealed batch, changes nothing
    ("8. Clerk screen", [
        "app/score_queue.py",
        "notebooks/31_clerk_test_setup.py",
        "notebooks/32_clerk_test_score.py data/clerk_test20_decisions.csv"]),
    ("9. Drift and monitoring", [
        "notebooks/09_drift.py",
        "notebooks/35_freight_fix.py",
        "notebooks/37_retrain.py",
        "notebooks/10_monitor.py --records {temp}"]),    # a rebuild is not a real monitoring run: no record kept
]

LEFT_OUT = {
    "notebooks/21_seal_final_batch.py": "would make a second sealed test, so you could pick the one you like",
    "notebooks/22_open_sealed_batch.py": "the Day 6 sealed test was opened once, on 2026-12-12",
    "notebooks/33_open_day9_batch.py": "the Day 9 sealed test was opened once, on 2026-12-18",
    "agent/invoice_agent.py": "needs a person to type APPROVE, and adds to the audit log",
}

# ---------- Files the steps make: deleted first, so an old copy cannot hide a broken step ----------
GENERATED = [
    "data/*.csv", "data/prepared/*.csv", "data/new_batch/*.csv", "data/harder_batch/*.csv",
    "data/next_quarter/*.csv", "data/day8_train", "models/*.joblib", "notebooks/models/*.joblib",
    "app/queue.json", "app/test20.json",
    "pm-artifacts/02-baseline.md", "pm-artifacts/02-baseline.png", "pm-artifacts/08-savings-by-threshold.png",
]
# ---------- Files no step can make again: never deleted, and checked before and after ----------
EVIDENCE = [
    "data/sample50_to_label.csv",           # the program manager's 50 hand labels
    "data/clerk_test20_decisions.csv",      # the program manager's 20 clerk decisions
    "data/test50_llm_answers*.csv", "data/new_batch/llm_answers.csv",    # Claude's saved answers
    "data/sealed/*", "data/day8_sealed/**/*", "data/monitor_runs/*", "agent/audit_log.csv", "agent/outbox/*",
]


def find(patterns):
    return {p for pattern in patterns for p in ROOT.glob(pattern)}


def fingerprints():
    """One fingerprint per evidence file. Line endings are ignored, because git may switch them."""
    return {p: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in find(EVIDENCE) if p.is_file()}


def check_safe_to_delete(files):
    """Stop if a generated file holds changes git has not saved. Files already missing are fine."""
    try:
        run = subprocess.run(["git", "status", "--porcelain", "--", *GENERATED], cwd=ROOT, capture_output=True, text=True)
    except FileNotFoundError:
        run = None
    if run is None or run.returncode:
        if files:
            sys.exit("STOP: git is not available here, so deleted files could not be restored. Run this in a git clone")
        return
    changed = [line for line in run.stdout.splitlines() if "D" not in line[:2]]
    if changed:
        sys.exit("STOP: these generated files have changes git has not saved. Commit or restore them first:\n"
                 + "\n".join(changed))


def show_steps():
    for stage, steps in STAGES:
        print(stage, *steps, sep="\n   ")
    print("Left out on purpose")
    for name, why in LEFT_OUT.items():
        print(f"   {name}: {why}")


def main():
    if "--list" in sys.argv:
        return show_steps()

    # A new script must be placed in a stage or left out on purpose, never forgotten
    known = {step.split()[0] for _, steps in STAGES for step in steps} | set(LEFT_OUT) | {"notebooks/ap_match.py"}
    found = {p.relative_to(ROOT).as_posix() for folder in ["notebooks", "app", "agent"] for p in (ROOT / folder).glob("*.py")}
    if known != found:
        sys.exit(f"STOP: update the step list in run_all.py. Not matched: {sorted(known ^ found)}")

    before = fingerprints()
    old = find(GENERATED) - set(before)
    check_safe_to_delete(old)
    for p in old:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
    print(f"Deleted {len(old)} generated files and folders. Kept {len(before)} evidence files\n")

    total, done, started = sum(len(steps) for _, steps in STAGES), 0, time.time()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"}      # readable log, charts without a screen
    with tempfile.TemporaryDirectory() as temp, open(LOG, "w", encoding="utf-8") as log:
        for stage, steps in STAGES:
            print(stage)
            for step in steps:
                done += 1
                script, *options = step.split()
                clock = time.time()
                run = subprocess.run([sys.executable, script, *[o.format(temp=temp) for o in options]], cwd=ROOT, env=env,
                                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, encoding="utf-8", errors="replace")
                log.write(f"\n===== {step} (exit code {run.returncode}) =====\n{run.stdout}")
                log.flush()
                print(f"   {done:>2}/{total}  {'ok    ' if run.returncode == 0 else 'FAILED'} {time.time() - clock:5.1f}s  {step}",
                      flush=True)
                if run.returncode:
                    print("\n" + "\n".join(run.stdout.splitlines()[-15:]))
                    sys.exit(f"\nSTOPPED at {step}. Full output: run_all.log\n"
                             "To put the deleted files back: git restore data models notebooks/models app pm-artifacts")

    after = fingerprints()
    touched = sorted(str(p.relative_to(ROOT)) for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    if touched:
        sys.exit(f"\nFAILED: evidence files changed: {touched}. Restore them with git")
    print(f"\nALL {total} STEPS PASSED in {time.time() - started:.0f} seconds. Evidence files unchanged: {len(after)}")
    print("Next: 'git status' lists any rebuilt file that differs from the committed one. No list means an exact match")


if __name__ == "__main__":
    main()
