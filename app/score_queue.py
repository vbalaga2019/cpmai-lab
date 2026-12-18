"""
Practice app: score the test invoices and write the clerk's review queue (synthetic data only).

Uses the chosen model and threshold below and today's match rules, keeps the invoices either one flags, and writes
app/queue.json for the browser page. Each flagged invoice gets up to 2 plain-English reasons, read
from the checks the decision tree actually made on that invoice, plus the PO and receipt figures
the clerk needs to check them. The queue is sorted by dollars at risk, most first.
Invoices the pipeline's duplicate rule marks are also named against the earlier invoice they seem to copy.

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

import tomllib

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "notebooks"))
FEATURES = importlib.import_module("12_classifier").FEATURES     # the same facts the model was trained on
DUPLICATE_WINDOW_DAYS = importlib.import_module("05_prepare").DUPLICATE_WINDOW_DAYS   # the pipeline's 60 days
from ap_match import PRICE_TOLERANCE, match_rules     # today's match rules, written once for every script
from sklearn.base import clone
from sklearn.model_selection import TimeSeriesSplit

# ---------- Choices ----------
MODEL_FILE = ROOT / "models" / "classifier_v0.1.joblib"   # the Day 5 decision tree
MODEL_NAME = "classifier v0.1"
THRESHOLD = 0.10            # Day 7: every threshold gave the same decisions; 0.10 was the tie-break
MIN_RISE = 0.05             # a check counts as a reason only if it raised the risk by 5 points or more
HIGH_BAND = 0.95            # scores at or above this are the High band; from THRESHOLD up to here, Medium
PAST = ROOT / "data" / "prepared"   # the original 5,000 invoices, outcomes known: the history for the track record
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
        # Name the clerk's 2% policy, not the tree's own split (2.3%): one limit on screen, not two.
        # Only used when the price is above the tree's split, which is above 2%, so the sentence stays true.
        return (f"Price is {value:.1f}% above the PO price. The match rule allows {PRICE_TOLERANCE:.0%}." if went_right
                else f"Price is within {limit:.1f}% of the PO price")
    if feature == "price_variance_usd":
        return f"Price is ${value:,.2f} over the PO" if went_right else "Price is close to the PO"
    if feature == "quantity_variance":
        # Say WHEN: the shortage is as of the invoice date. Later receipts may have covered it (the evidence box shows that)
        return (f"When invoiced, billed {value:g} more {'unit' if value == 1 else 'units'} than had been received" if went_right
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


def add_evidence(df):
    """Add the PO and receipt figures a clerk needs to check a flag, and the dollars at risk.
    Received and billed quantities are totals on the PO as of the invoice date: the same rule as
    05_prepare.py, so the screen shows exactly what the model saw."""
    invoices = pd.read_csv(BATCH / "invoices.csv")[["invoice_id", "invoice_number", "invoice_quantity",
                                                     "invoice_unit_price"]]
    orders = pd.read_csv(BATCH / "purchase_orders.csv")[["po_number", "po_quantity", "po_unit_price"]]
    receipts = pd.concat([pd.read_csv(BATCH / name) for name in ["goods_receipts.csv", "late_receipts.csv"]])
    df = df.merge(invoices, on="invoice_id", how="left").merge(orders, on="po_number", how="left")

    # Units received on the PO up to the invoice date: what the MODEL saw (later receipts were not known yet)
    seen = df[["invoice_id", "po_number", "invoice_date"]].merge(receipts, on="po_number")
    seen = seen[seen["receipt_date"] <= seen["invoice_date"]]
    df["received_to_date"] = df["invoice_id"].map(seen.groupby("invoice_id")["received_quantity"].sum()).fillna(0)

    # Units received on the PO by now: what the CLERK can see when working the hold.
    # Leakage rules limit what a model learns from, not what a person checks. Many goods arrive after the bill
    df["received_now"] = df["po_number"].map(receipts.groupby("po_number")["received_quantity"].sum()).fillna(0)

    # Units billed on the PO so far, this invoice included
    df = df.sort_values(["invoice_date", "invoice_id"])
    df["billed_to_date"] = df.groupby("po_number")["invoice_quantity"].cumsum()

    # Dollars at risk today = what is billed beyond what the PO price and the receipts posted by now support:
    #   price above the PO on every unit billed, plus units billed but still not received, at the agreed price.
    #   Counted this way, an invoice with both problems is not charged twice.
    over_price = (df["invoice_unit_price"] - df["po_unit_price"]).clip(lower=0) * df["invoice_quantity"]
    not_received = (df["billed_to_date"] - df["received_now"]).clip(lower=0).clip(upper=df["invoice_quantity"])
    df["at_risk"] = over_price + not_received * df[["invoice_unit_price", "po_unit_price"]].min(axis=1)
    df.loc[df["po_unit_price"].isna(), "at_risk"] = df["invoice_amount"]     # no PO: the whole bill is unsupported
    return df


def duplicate_checks(df):
    """For invoices the pipeline marked as a possible duplicate, name the earlier invoice they seem to copy.
    This is the pipeline's duplicate RULE (05_prepare.py), shown on its own: the model never uses it.
    Returns {invoice_id: sentence}."""
    digits = df["invoice_number"].astype(str).str.replace(r"\D", "", regex=True).str.lstrip("0")
    bills = df.assign(digits=digits, date=pd.to_datetime(df["invoice_date"]))
    found = {}
    for r in bills[bills["possible_duplicate"] == 1].itertuples():
        earlier = bills[(bills["vendor_id"] == r.vendor_id) & (bills["date"] <= r.date) & (bills["invoice_id"] != r.invoice_id)]
        same_number = earlier[(earlier["digits"] == r.digits) & (r.digits != "")]
        same_amount = earlier[(earlier["invoice_amount"] == r.invoice_amount)
                              & ((r.date - earlier["date"]).dt.days <= DUPLICATE_WINDOW_DAYS)]
        if len(same_number):                       # the stronger sign: the same bill number, retyped
            match, why = same_number.iloc[-1], f"same invoice number digits ({r.digits})"
        elif len(same_amount):
            match, why = same_amount.iloc[-1], f"same amount within {DUPLICATE_WINDOW_DAYS} days, and the PO is now billed beyond what was ordered"
        else:
            found[r.invoice_id] = "Possible duplicate: the earlier invoice could not be identified"
            continue
        found[r.invoice_id] = (f"Possible duplicate of invoice {match['invoice_number']} "
                               f"({match['invoice_id']}, {match['invoice_date']}): {why}")
    return found


def rule_hits(df):
    """Which of today's match rules each invoice breaks, in plain English (empty list = passes all).
    Built from the same tests as ap_match.match_rules, and checked against it so the two never drift apart."""
    tests = {
        f"Price over {PRICE_TOLERANCE:.0%}": df["price_variance_pct"] > PRICE_TOLERANCE * 100,
        "Billed more than received": df["quantity_variance"] > 0,
        "Possible duplicate": df["possible_duplicate"] == 1,
        "No PO": df["price_variance_pct"].isna(),
    }
    hits = [[name for name, broke in tests.items() if broke.loc[i]] for i in df.index]
    if [bool(h) for h in hits] != match_rules(df).tolist():
        raise SystemExit("STOP: the rule breakdown here no longer matches ap_match.py. Update rule_hits.")
    return hits


def band(score, model_flag):
    """The risk band a clerk sees instead of the raw score."""
    if not model_flag:
        return "Rules only"
    return "High" if score >= HIGH_BAND else "Medium"


def track_record():
    """How flags in each band turned out on PAST invoices the model had not seen yet.
    Uses the original 5,000 invoices, whose outcomes are known, and the Day 5 test: train the same
    recipe on earlier invoices, flag the later ones, repeat over 5 time slices. The answer key of the
    batch being scored is never used, so the screen cannot leak the answers.
    Returns {band: {"flags": n, "real": n}}."""
    past = pd.concat([pd.read_csv(PAST / f) for f in ["train.csv", "test.csv"]])
    past = past.sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True)
    recipe = importlib.import_module("12_classifier").MODELS["Decision tree"]   # the recipe behind v0.1
    target = importlib.import_module("12_classifier").TARGET
    bands = pd.Series(None, index=past.index, dtype=object)
    for earlier, later in TimeSeriesSplit(n_splits=5).split(past):
        m = clone(recipe).fit(past.loc[earlier, FEATURES], past.loc[earlier, target])
        scores = m.predict_proba(past.loc[later, FEATURES])[:, list(m.classes_).index(1)]
        bands.loc[later] = [band(s, True) if s >= THRESHOLD else None for s in scores]   # None = model passed it
        # Invoices the model passed but the rules flag belong to the Rules only band
        rules_only = match_rules(past.loc[later]) & (scores < THRESHOLD)
        bands.loc[later[rules_only.to_numpy()]] = "Rules only"
    record = {}
    for name in ["High", "Medium", "Rules only"]:
        chosen = bands == name
        record[name] = {"flags": int(chosen.sum()), "real": int(past.loc[chosen, target].sum())}
    return record


def number(value, places=2):
    """A plain number for the JSON file, or None when the value is blank (for example, no PO)."""
    return None if pd.isna(value) else round(float(value), places)


def main():
    # ---------- 1. Load the invoices, with vendor names, PO and receipt figures for the screen ----------
    df = add_evidence(pd.read_csv(BATCH / "prepared.csv"))
    df = df.merge(pd.read_csv(ROOT / "data" / "vendors.csv")[["vendor_id", "vendor_name"]], on="vendor_id", how="left")

    # ---------- 2. Score every invoice with the model AND today's rules; keep those either one flags ----------
    # Keeping only the model's flags would hide any invoice the rules catch and the model misses
    model = joblib.load(MODEL_FILE)
    df["score"] = model.predict_proba(df[FEATURES])[:, list(model.classes_).index(1)]
    df["model_flag"] = df["score"] >= THRESHOLD
    df["rules"] = rule_hits(df)
    df["agreement"] = [("Both" if m else "Rules only") if r else ("Model only" if m else "Neither")
                       for m, r in zip(df["model_flag"], df["rules"])]
    flagged = df[df["agreement"] != "Neither"].copy()
    flagged["band"] = [band(s, m) for s, m in zip(flagged["score"], flagged["model_flag"])]
    flagged["reasons"] = reasons(model, flagged[FEATURES])
    duplicates = duplicate_checks(df)              # looks across ALL invoices, flagged or not, for the earlier bill
    flagged["duplicate"] = flagged["invoice_id"].map(duplicates)

    # Most money at risk first: the model's scores are nearly all tied, so they cannot order the work.
    # Score breaks a tie, then invoice id so reruns give the same order
    flagged = flagged.sort_values(["at_risk", "score", "invoice_id"], ascending=[False, False, True])

    # ---------- 3. Write the queue: only what a clerk should see, no answer key ----------
    queue = {
        "model": MODEL_NAME,
        "threshold": THRESHOLD,
        # v10: minutes per exception before this screen [Estimate], from the baseline config, written once
        "baseline_minutes": tomllib.loads((ROOT / "config" / "baseline_cost.toml").read_text())["minutes_per_exception"],
        "price_tolerance_pct": PRICE_TOLERANCE * 100,   # v9: the page greys gaps the rule allows (from ap_match, written once)
        "batch": "data/new_batch (development batch, synthetic)",
        "invoices_scored": len(df),
        "flagged": len(flagged),
        "agreement": {k: int((flagged["agreement"] == k).sum()) for k in ["Both", "Model only", "Rules only"]},
        "track_record": track_record(),
        "track_record_source": "original 5,000 invoices, each flagged by a model trained only on earlier invoices",
        "invoices": [
            {"invoice_id": r.invoice_id, "invoice_number": str(r.invoice_number), "po_number": r.po_number,
             "invoice_date": r.invoice_date, "vendor_id": r.vendor_id, "vendor_name": r.vendor_name,
             "amount": round(float(r.invoice_amount), 2), "at_risk": number(r.at_risk),
             "score": round(float(r.score), 3), "band": r.band,     # score kept for audit; the screen shows the band
             "model_flag": bool(r.model_flag), "reasons": r.reasons,
             "rules": r.rules, "agreement": r.agreement,
             "duplicate": r.duplicate if isinstance(r.duplicate, str) else None,   # the rule's finding, or none
             # Evidence for the clerk: PO, receipts and this bill
             "po_unit_price": number(r.po_unit_price), "invoice_unit_price": number(r.invoice_unit_price),
             "po_quantity": number(r.po_quantity, 0), "received_to_date": number(r.received_to_date, 0),
             "received_now": number(r.received_now, 0),
             "billed_to_date": number(r.billed_to_date, 0), "invoice_quantity": number(r.invoice_quantity, 0)}
            for r in flagged.itertuples()
        ],
    }
    OUT.write_text(json.dumps(queue, indent=1), encoding="utf-8")   # no run time stamped, so reruns are identical
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(flagged):,} of {len(df):,} invoices flagged by the model "
          f"(threshold {THRESHOLD}) or the rules")


if __name__ == "__main__":
    main()
