"""
Phase IV: a first simple model for spotting invoice exceptions (synthetic data).

One small decision tree: a chain of at most 3 yes/no questions, readable by an AP clerk.
It learns from older invoices and is scored on later ones it has never seen.
Run after 05_prepare.py:
    python notebooks/10_simple_model.py
"""
from pathlib import Path

import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

# ---------- Choices fixed before the run ----------
MAX_QUESTIONS = 3     # how many questions deep the tree may go
SEED = 42

PREPARED = Path(__file__).resolve().parent.parent / "data" / "prepared"
TARGET = "is_exception"
NOT_FEATURES = ["invoice_id", "po_number", "vendor_id", "invoice_date", TARGET]   # tracing columns and the answer

# ---------- 1. Load ----------
train = pd.read_csv(PREPARED / "train_by_date.csv")
test = pd.read_csv(PREPARED / "test_by_date.csv")
features = [c for c in train.columns if c not in NOT_FEATURES]

# ---------- 2. Learn from the older invoices only ----------
tree = DecisionTreeClassifier(max_depth=MAX_QUESTIONS, random_state=SEED)
tree.fit(train[features], train[TARGET])

# ---------- 3. Score on the later invoices ----------
flagged = tree.predict(test[features]) == 1
real = test[TARGET] == 1
missed = test[real & ~flagged]            # real problems the model let through: we may pay wrongly
false_alarms = test[~real & flagged]      # clean invoices sent for review: wasted clerk time

print(f"Learned from {len(train):,} invoices, scored on {len(test):,} later ones ({real.sum()} real exceptions)\n")
print(f"Do nothing (call all clean): {(~real).mean():.1%} accuracy, {real.sum()} missed")
print(f"Decision tree:               {(flagged == real).mean():.1%} accuracy, {len(missed)} missed, "
      f"{len(false_alarms)} clean invoices flagged by mistake\n")
print("The questions the tree asks (class 1 = exception):")
print(export_text(tree, feature_names=features, decimals=2))
for name, rows in {"Missed exceptions": missed, "False alarms": false_alarms}.items():
    if len(rows):
        print(f"{name}:\n{rows[['invoice_id'] + features].T.to_string(header=False)}\n")
