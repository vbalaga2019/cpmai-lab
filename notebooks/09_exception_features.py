"""
Step 9 (Phase III): which features matter most for spotting invoice exceptions?

Contest on later invoices: match rules, a model with every feature, and a model that
sees only what is known when the PO is raised. All data is synthetic.
Run after 02_generate_holds.py:
    python notebooks/09_exception_features.py
"""
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score

# ---------- Assumptions you can change (choices, not facts) ----------
SEED = 42
EARLY_SHARE = 0.70        # learn from the first 70% of POs, test on the rest

DATA = Path(__file__).resolve().parent.parent / "data"

# ---------- 1. Load: one row per invoice ----------
holds = pd.read_csv(DATA / "hold_history.csv")
receipts = pd.read_csv(DATA / "goods_receipts.csv", parse_dates=["receipt_date"])
orders = pd.read_csv(DATA / "purchase_orders.csv", parse_dates=["po_date"]).drop(columns="vendor_id")
df = (pd.read_csv(DATA / "invoices.csv", parse_dates=["invoice_date"])
      .merge(orders, on="po_number")
      .merge(pd.read_csv(DATA / "vendors.csv"), on="vendor_id")
      .merge(pd.read_csv(DATA / "answer_key.csv"), on="invoice_id")
      .sort_values("invoice_id").reset_index(drop=True))
df["exception"] = df["true_cause"] != "clean"          # the answer: never used as a feature
df["held"] = df["invoice_id"].isin(holds["invoice_id"])  # what the match rules flagged

# ---------- 2a. Features known when the invoice arrives ----------
billed = df.groupby("po_number")["invoice_quantity"].cumsum()
arrived = df[["invoice_id", "po_number", "invoice_date"]].merge(receipts, on="po_number")
arrived = arrived[arrived["receipt_date"] <= arrived["invoice_date"]]   # no future receipts
received = df["invoice_id"].map(arrived.groupby("invoice_id")["received_quantity"].sum()).fillna(0)

df["Price variance"] = df["invoice_unit_price"] / df["po_unit_price"] - 1
df["Share not yet received"] = (billed - received) / df["invoice_quantity"]
df["Billed against ordered"] = billed / df["po_quantity"]
df["Same bill seen before"] = df.duplicated(["po_number", "invoice_quantity", "invoice_unit_price"])

# ---------- 2b. Features already known when the PO is raised ----------
df["Supplier size"] = df["vendor_size"].map({"Small": 1, "Medium": 2, "Large": 3})
df["Category"] = df["category"].astype("category").cat.codes
df["PO amount"] = df["po_quantity"] * df["po_unit_price"]
# Supplier's hold rate on invoices dated before this PO (overall rate so far if no history)
def past_hold_rate(row):
    earlier = df[df["invoice_date"] < row["po_date"]]
    own = earlier[earlier["vendor_id"] == row["vendor_id"]]
    return own["held"].mean() if len(own) else earlier["held"].mean() if len(earlier) else 0
df["Past hold rate"] = df.apply(past_hold_rate, axis=1)

AT_PO = ["Supplier size", "Category", "Past hold rate", "PO amount"]
AT_INVOICE = ["Price variance", "Share not yet received", "Billed against ordered", "Same bill seen before"]

# ---------- 3. Split by PO date, so a PO is never in both parts ----------
cut = orders["po_date"].sort_values().iloc[int(len(orders) * EARLY_SHARE)]
train = df[(df["po_date"] < cut) & (df["invoice_date"] < cut)]
test = df[df["po_date"] >= cut].copy()
base = test["exception"].mean()
checks = int(test["held"].sum())            # everyone may check as many invoices as the rules did
print(f"Learn from {len(train)} invoices, test on {len(test)} (POs from {cut:%Y-%m-%d})")
print(f"Real exceptions in the test: {test['exception'].sum()} ({base:.0%}). Each method checks {checks}.\n")

# ---------- 4. The contest ----------
def fit(features):
    model = RandomForestClassifier(n_estimators=300, min_samples_leaf=10, random_state=SEED)
    return model.fit(train[features], train["exception"])

def report(name, found, auc=None):
    print(f"   {name:32} found {found:5.0f} of {test['exception'].sum()}, {found / checks:4.0%} of checks useful"
          + (f", ranking score {auc:.2f} (0.50 = guessing)" if auc else ""))

print("Contest on later invoices")
report("Guessing", checks * base)
for name, features in {"Model, known at PO only": AT_PO, "Model, all eight features": AT_INVOICE + AT_PO}.items():
    model = fit(features)
    score = pd.Series(model.predict_proba(test[features])[:, 1], index=test.index)
    report(name, test.loc[score.nlargest(checks).index, "exception"].sum(), roc_auc_score(test["exception"], score))
report("Match rules", (test["held"] & test["exception"]).sum())

# ---------- 5. Rank the features: scramble one at a time, see how far the score drops ----------
drop = permutation_importance(model, test[features], test["exception"], scoring="roc_auc",
                              n_repeats=20, random_state=SEED)
ranking = pd.Series(drop.importances_mean, index=features).sort_values(ascending=False)
print("\nDrop in ranking score when each feature is scrambled (all-eight model)")
print(ranking.round(3).to_string())
