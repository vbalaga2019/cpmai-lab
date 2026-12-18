"""
Practice app: score the test invoices and write the clerk's review queue (synthetic data only).

Uses the chosen model and threshold below, keeps only the invoices the model flags, and writes
app/queue.json for the browser page. Each flagged invoice gets up to 2 plain-English reasons, read
from the checks the decision tree actually made on that invoice.

The answer key is NOT written to the queue: a clerk must not see the right answer.
Uses the development batch (data/new_batch). The sealed final batch is never touched.

Run from the project folder:
    .venv/Scripts/python.exe app/score_queue.py
Then serve the page and open http://localhost:8000
    .venv/Scripts/python.exe -m http.server 8000 --directory app
"""
import importlib
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "notebooks"))
FEATURES = importlib.import_module("12_classifier").FEATURES     # the same facts the model was trained on

# ---------- Choices ----------
MODEL_FILE = ROOT / "models" / "classifier_v0.1.joblib"   # the Day 5 decision tree
MODEL_NAME = "classifier v0.1"
THRESHOLD = 0.10            # Day 7: every threshold gave the same decisions; 0.10 was the tie-break
MIN_RISE = 0.05             # a check counts as a reason only if it raised the risk by 5 points or more
BATCH = ROOT / "data" / "new_batch"
OUT = ROOT / "app" / "queue.json"


def describe(feature, value, went_right, limit):
    """Turn one check the tree made into a plain-English sentence about this invoice.
    The tree sends an invoice right when its value is above the limit."""
    if pd.isna(value):
        if feature.startswith("price_variance"):
            return "No PO price to compare with"
        return f"{feature.replace('_', ' ')} is missing"
    if feature == "price_variance_pct":
        return (f"Price is {value:.1f}% above the PO price (model's limit {limit:.1f}%)" if went_right
                else f"Price is within {limit:.1f}% of the PO price")
    if feature == "price_variance_usd":
        return f"Price is ${value:,.2f} over the PO" if went_right else "Price is close to the PO"
    if feature == "quantity_variance":
        return (f"Billed {value:g} more units than were received" if went_right
                else "Billed quantity matches what was received")
    if feature == "days_po_to_invoice":
        side = "more than" if went_right else "within"
        return f"Invoice came {value:g} days after the PO ({side} {limit:.0f} days)"
    if feature == "days_receipt_to_invoice":
        side = "more than" if went_right else "within"
        return f"Invoice came {value:g} days after the goods arrived ({side} {limit:.0f} days)"
    if feature == "invoice_amount":
        side = "above" if went_right else "at or below"
        return f"Invoice amount ${value:,.0f} is {side} ${limit:,.0f}"
    if feature == "possible_duplicate":
        return "Looks like a possible duplicate of another invoice" if went_right else "No duplicate found"
    return f"{feature} {'>' if went_right else '<='} {limit:.2f}"      # fallback for a new feature


def reasons(model, X):
    """For each invoice, the checks on its path through the tree that raised its risk the most (up to 2)."""
    tree = model.tree_
    col = list(model.classes_).index(1)
    risk = tree.value[:, 0, col] / tree.value[:, 0, :].sum(axis=1)     # share of exceptions at each node
    paths = model.decision_path(X)                                      # which nodes each invoice passed through
    out = []
    for i in range(len(X)):
        nodes = paths.indices[paths.indptr[i]:paths.indptr[i + 1]]      # root first: a child's id is above its parent's
        found = []
        for parent, child in zip(nodes[:-1], nodes[1:]):
            rise = risk[child] - risk[parent]
            if rise >= MIN_RISE:
                feature = FEATURES[tree.feature[parent]]
                text = describe(feature, X.iloc[i][feature], child == tree.children_right[parent],
                                tree.threshold[parent])
                found.append((rise, text))
        out.append([text for _, text in sorted(found, reverse=True)[:2]])
    return out


def main():
    # ---------- 1. Load the invoices, with vendor names and invoice numbers for the screen ----------
    df = pd.read_csv(BATCH / "prepared.csv")
    df = df.merge(pd.read_csv(BATCH / "invoices.csv")[["invoice_id", "invoice_number"]], on="invoice_id", how="left")
    df = df.merge(pd.read_csv(ROOT / "data" / "vendors.csv")[["vendor_id", "vendor_name"]], on="vendor_id", how="left")

    # ---------- 2. Score every invoice, keep those at or above the threshold ----------
    model = joblib.load(MODEL_FILE)
    df["score"] = model.predict_proba(df[FEATURES])[:, list(model.classes_).index(1)]
    flagged = df[df["score"] >= THRESHOLD].copy()
    flagged["reasons"] = reasons(model, flagged[FEATURES])

    # Highest risk first. Many invoices share a score, so the bigger amount goes first on a tie
    flagged = flagged.sort_values(["score", "invoice_amount", "invoice_id"], ascending=[False, False, True])

    # ---------- 3. Write the queue: only what a clerk should see, no answer key ----------
    queue = {
        "model": MODEL_NAME,
        "threshold": THRESHOLD,
        "batch": "data/new_batch (development batch, synthetic)",
        "invoices_scored": len(df),
        "flagged": len(flagged),
        "invoices": [
            {"invoice_id": r.invoice_id, "invoice_number": str(r.invoice_number), "po_number": r.po_number,
             "invoice_date": r.invoice_date, "vendor_id": r.vendor_id, "vendor_name": r.vendor_name,
             "amount": round(float(r.invoice_amount), 2), "score": round(float(r.score), 3), "reasons": r.reasons}
            for r in flagged.itertuples()
        ],
    }
    OUT.write_text(json.dumps(queue, indent=1), encoding="utf-8")   # no run time stamped, so reruns are identical
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(flagged):,} of {len(df):,} invoices flagged at threshold {THRESHOLD}")


if __name__ == "__main__":
    main()
