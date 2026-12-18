"""
Clerk exercise: set up a 20-invoice disagreement test (synthetic data, practice only).

Why: the version 1 test (10 price holds, all rejected in about 3 seconds) could not show who is right
when the clerk and the model disagree, because there was nothing to disagree about.
This sample is built so that a careful clerk SHOULD overrule the model on about half of it.

The model flags all 20 (every row on today's queue is "Both"). The right action, written BEFORE anyone works it:
    Price more than 2% over the PO               -> not Approve (Reject or Send to buyer)        6 invoices
    Billed more than received, goods since arrived -> Approve (the receipt now supports the bill)  8 invoices
    Billed more than received, still short        -> not Approve                                   2 invoices
    Possible duplicate, a true duplicate          -> Reject                                        3 invoices
    Possible duplicate, actually clean            -> Approve                                       1 invoice
So 9 of 20 should be approved: 9 places where the right answer disagrees with the model's flag.

Writes:
    app/test20.json            what the clerk sees (no answer key). Open http://localhost:8000/?queue=test20
    data/clerk_test20_key.csv  the right actions, kept OUTSIDE the app folder so the page cannot serve it
Run after app/score_queue.py:
    .venv/Scripts/python.exe notebooks/31_clerk_test_setup.py
Then score the downloaded CSV with notebooks/32_clerk_test_score.py.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "app" / "queue.json"
ANSWERS = ROOT / "data" / "new_batch" / "answer_key.csv"
OUT_QUEUE = ROOT / "app" / "test20.json"
OUT_KEY = ROOT / "data" / "clerk_test20_key.csv"
SEED = 20       # fixed, so the same 20 invoices are picked every run

# How many of each kind, and the right action for each (fixed before the test)
PLAN = [  # (group, how many, right action, why)
    ("price hold", 6, "not approve", "Price more than 2% over the PO: credit or buyer confirmation needed"),
    ("short, goods since arrived", 8, "approve", "Receipts posted after the invoice now cover what was billed"),
    ("short, still not received", 2, "not approve", "Billed for goods still not received"),
    ("true duplicate", 3, "reject", "Same supplier billed the same thing twice"),
    ("duplicate flag, clean", 1, "approve", "The duplicate rule fired, but this is a genuine invoice"),
]


def group_of(r):
    """Which kind of hold a row is, from what the clerk can see plus the answer key."""
    if r["duplicate"] is not None and not pd.isna(r["duplicate"]):
        return "true duplicate" if r["true_cause"] == "duplicate" else "duplicate flag, clean"
    if "Price over 2%" in r["rules"]:
        return "price hold"
    if r["billed_to_date"] > r["received_to_date"]:
        return "short, still not received" if r["billed_to_date"] > r["received_now"] else "short, goods since arrived"
    return "other"


def main():
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    rows = pd.DataFrame(queue["invoices"]).merge(pd.read_csv(ANSWERS), on="invoice_id", validate="one_to_one")
    rows["group"] = rows.apply(group_of, axis=1)

    picked = []
    for group, n, action, why in PLAN:
        pool = rows[rows["group"] == group]
        sample = pool.sample(n=min(n, len(pool)), random_state=SEED).assign(right_action=action, why=why)
        picked.append(sample)
    picked = pd.concat(picked).sample(frac=1, random_state=SEED)       # shuffle: the kinds must not come in blocks

    # What the clerk sees: the same fields as the main queue, in the shuffled order, no answer key
    ids = list(picked["invoice_id"])
    by_id = {inv["invoice_id"]: inv for inv in queue["invoices"]}
    test = {k: v for k, v in queue.items() if k != "invoices"}
    test.update({
        "test_name": "Clerk test: 20 invoices from the 900-invoice queue, in random order",
        "flagged": len(ids),
        "invoices_scored": len(queue["invoices"]),
        "agreement": {k: sum(by_id[i]["agreement"] == k for i in ids) for k in ["Both", "Model only", "Rules only"]},
        "invoices": [by_id[i] for i in ids],
    })
    OUT_QUEUE.write_text(json.dumps(test, indent=1), encoding="utf-8")

    key = picked[["invoice_id", "group", "true_cause", "model_flag", "right_action", "why"]]
    key.to_csv(OUT_KEY, index=False)
    print(f"Wrote {OUT_QUEUE.relative_to(ROOT)} ({len(ids)} invoices) and {OUT_KEY.relative_to(ROOT)}")
    print(key.groupby(["group", "right_action"]).size().to_string())


if __name__ == "__main__":
    main()
