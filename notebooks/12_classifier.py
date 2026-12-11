"""
Phase IV: invoice exception classifier v0.1 (synthetic data).

1. Compare two simple models on the ORIGINAL invoices only, always learning from earlier ones
   and checking on later ones.
2. Pick one by a rule fixed in advance, and train it on all the original invoices.
3. Score it ONCE on the new batch, next to the match rules.
Run after 11_new_test_batch.py:
    python notebooks/12_classifier.py
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

# ---------- Choices fixed before the run ----------
SEED = 42
# Supplier size, past exception rate and past invoice count are left out, as agreed at the Day 4 gate
FEATURES = ["price_variance_pct", "price_variance_usd", "quantity_variance", "days_po_to_invoice",
            "days_receipt_to_invoice", "invoice_amount", "possible_duplicate"]
TARGET = "is_exception"
# Selection rule: fewest mistakes (missed exceptions + false alarms). On a tie, fewest missed

ROOT = Path(__file__).resolve().parent.parent
PREPARED = ROOT / "data" / "prepared"

MODELS = {
    # Adds up weighted evidence, like a credit score
    "Logistic regression": make_pipeline(SimpleImputer(add_indicator=True), StandardScaler(),
                                         LogisticRegression(max_iter=1000)),
    # A short chain of yes/no questions, as on Day 4
    "Decision tree": DecisionTreeClassifier(max_depth=3, random_state=SEED),
}


def match_rules(df, hold_if_no_po=True):
    """The free alternative: price over 2% out, billed more than received, a possible duplicate, or no PO."""
    flagged = (df["price_variance_pct"].abs() > 2) | (df["quantity_variance"] > 0) | (df["possible_duplicate"] == 1)
    if hold_if_no_po:
        # A blank price variance means there was no PO to compare with. "Can't check" must never mean "fine"
        flagged = flagged | df["price_variance_pct"].isna()
    return flagged


def count_mistakes(real, flagged):
    """Return (exceptions missed, clean invoices wrongly held)."""
    return int((real & ~flagged).sum()), int((~real & flagged).sum())


def main():
    # ---------- 1. Compare the models on the original invoices ----------
    old = pd.concat([pd.read_csv(PREPARED / f) for f in ["train.csv", "test.csv"]])   # all 5,000
    old = old.sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True)
    results = {}
    for name, model in MODELS.items():
        missed = false_alarms = 0
        for past, later in TimeSeriesSplit(n_splits=5).split(old):
            model.fit(old.loc[past, FEATURES], old.loc[past, TARGET])
            m, f = count_mistakes(old.loc[later, TARGET] == 1, model.predict(old.loc[later, FEATURES]) == 1)
            missed, false_alarms = missed + m, false_alarms + f
        results[name] = (missed + false_alarms, missed, false_alarms)
        print(f"{name:<20} missed {missed:>3}, false alarms {false_alarms:>3}   (original invoices)")

    # ---------- 2. Pick one, and train it on all the original invoices ----------
    winner = min(results, key=results.get)      # compares total first, then missed
    model = MODELS[winner].fit(old[FEATURES], old[TARGET])
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models" / "classifier_v0.1.joblib")
    print(f"\nChosen for v0.1: {winner}")
    if winner == "Decision tree":
        print(export_text(model, feature_names=FEATURES, decimals=2))

    # ---------- 3. One final score on the new batch ----------
    new = pd.read_csv(ROOT / "data" / "new_batch" / "prepared.csv")
    new = new.merge(pd.read_csv(ROOT / "data" / "new_batch" / "answer_key.csv"), on="invoice_id")
    real = new[TARGET] == 1
    flags = {"Match rules": match_rules(new), "Classifier v0.1": model.predict(new[FEATURES]) == 1}
    print(f"FINAL SCORE: {len(new):,} new invoices, {real.sum()} real exceptions")
    for name, flagged in flags.items():
        missed, false_alarms = count_mistakes(real, flagged)
        print(f"   {name:<16} {(flagged == real).mean():.2%} accurate, missed {missed}, false alarms {false_alarms}")
    print(f"   Invoices where the two disagree: {(flags['Match rules'] != flags['Classifier v0.1']).sum()}")
    for name, flagged in flags.items():
        print(f"\n{name}, mistakes:")
        wrong = new[flagged != real]
        print(wrong[["invoice_id", "po_number", "true_cause"] + FEATURES].to_string(index=False) if len(wrong) else "none")


if __name__ == "__main__":
    main()
