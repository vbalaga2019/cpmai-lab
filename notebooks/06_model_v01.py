"""
Phase IV: logistic regression and decision tree v0.1, next to the Day 2 rules (synthetic data).

Both models learn from data/prepared/train.csv and are scored on data/prepared/test.csv.
The Day 2 rules are scored on the same test invoices, so the table compares like with like.
It then shows which facts drive each model, and how big one problem must be before the model holds an invoice.
Run after 05_prepare.py:
    python notebooks/06_model_v01.py
"""
from contextlib import redirect_stdout
from pathlib import Path
import importlib
import io

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PREPARED = HERE.parent / "data" / "prepared"
MODELS_FOLDER = HERE / "models"

# Same model settings and same seven features as 12_classifier.py, so the two scripts cannot drift apart.
# Supplier size and supplier history are left out, as agreed at the Day 4 gate
setup = importlib.import_module("12_classifier")
FEATURES, TARGET = setup.FEATURES, setup.TARGET
SEED = 42
SHUFFLES = 20      # repeat each scramble and average, so one lucky shuffle cannot mislead us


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


def drivers(model, test, real):
    """Scramble one fact at a time and count the extra mistakes. More mistakes = the model relies on it more."""
    rng = np.random.default_rng(SEED)
    usual = ((model.predict(test[FEATURES]) == 1) != real).sum()
    extra = {}
    for feature in FEATURES:
        scrambled, mistakes = test[FEATURES].copy(), []
        for _ in range(SHUFFLES):
            scrambled[feature] = rng.permutation(test[feature].to_numpy())
            mistakes.append(((model.predict(scrambled) == 1) != real).sum())
        extra[feature] = np.mean(mistakes) - usual
    return pd.Series(extra).sort_values(ascending=False).round(0).astype(int)


def smallest_hold(model, train, feature, sizes):
    """Take a typical invoice with nothing wrong, raise ONE problem, and return the first size the model holds."""
    typical = train[FEATURES].median()
    typical[["price_variance_pct", "price_variance_usd", "quantity_variance", "possible_duplicate"]] = 0
    trial = pd.DataFrame([typical] * len(sizes)).reset_index(drop=True)
    trial[feature] = sizes
    held = model.predict(trial[FEATURES]) == 1
    return sizes[held.argmax()] if held.any() else None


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

    # ---------- 5. What drives each model ----------
    for name, model in setup.MODELS.items():
        print(f"\n{name}: top 5 facts, by extra mistakes when that fact is scrambled")
        print(drivers(model, test, real).head(5).to_string())
        units = smallest_hold(model, train, "quantity_variance", np.arange(1, 1001))
        price = smallest_hold(model, train, "price_variance_pct", np.arange(0.1, 10, 0.1).round(1))
        print(f"   On its own, it takes {units} unit(s) short, or a price {price}% over the PO, to trigger a hold")


if __name__ == "__main__":
    main()
