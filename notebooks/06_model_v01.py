"""
Phase IV: logistic regression and decision tree v0.1, next to the Day 2 rules (synthetic data).

Both models learn from data/prepared/train.csv and are scored on data/prepared/test.csv.
The Day 2 rules are scored on the same test invoices, so the table compares like with like.
Run after 05_prepare.py:
    python notebooks/06_model_v01.py
"""
from contextlib import redirect_stdout
from pathlib import Path
import importlib
import io

import joblib
import pandas as pd

HERE = Path(__file__).resolve().parent
PREPARED = HERE.parent / "data" / "prepared"
MODELS_FOLDER = HERE / "models"

# Same model settings and same seven features as 12_classifier.py, so the two scripts cannot drift apart.
# Supplier size and supplier history are left out, as agreed at the Day 4 gate
setup = importlib.import_module("12_classifier")
FEATURES, TARGET = setup.FEATURES, setup.TARGET


def day_2_flags():
    """Run the Day 2 benchmark script quietly and return which invoices its three rules flagged."""
    with redirect_stdout(io.StringIO()):
        benchmark = importlib.import_module("03_rules_benchmark")
    return benchmark.inv.set_index("invoice_id")["flagged"]


def score(name, real, flagged):
    """One row of the results table."""
    return {"": name,
            "Real exceptions caught": f"{(real & flagged).sum()} of {real.sum()}",
            "Good invoices wrongly flagged": f"{(~real & flagged).sum()} of {(~real).sum()}",
            "Overall accuracy": f"{(real == flagged).mean():.1%}"}


def main():
    # ---------- 1. Load ----------
    train = pd.read_csv(PREPARED / "train.csv")
    test = pd.read_csv(PREPARED / "test.csv")
    real = test[TARGET] == 1
    assert not set(train["invoice_id"]) & set(test["invoice_id"]), "An invoice is in both train and test"

    # ---------- 2. Score the Day 2 rules on the same test invoices ----------
    rows = [score("Day 2 rules", real, test["invoice_id"].map(day_2_flags()).astype(bool))]

    # ---------- 3. Train each model on train only, score it on test, and save it ----------
    MODELS_FOLDER.mkdir(exist_ok=True)
    for name, model in setup.MODELS.items():
        model.fit(train[FEATURES], train[TARGET])
        rows.append(score(name, real, pd.Series(model.predict(test[FEATURES]) == 1, index=test.index)))
        joblib.dump(model, MODELS_FOLDER / f"{name.lower().replace(' ', '_')}_v01.joblib")

    # ---------- 4. Results ----------
    rows.append(score("Do nothing (pay everything)", real, pd.Series(False, index=test.index)))
    print(f"Learned from {len(train):,} invoices, scored on {len(test):,} others\n")
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\nModels saved to {MODELS_FOLDER}")


if __name__ == "__main__":
    main()
