"""
Model monitor: does a new batch of invoices still look like the data the model learned from? (synthetic data)

Five kinds of check, each GREEN, AMBER or RED:
    1  inputs            has the spread of any of the model's seven facts shifted?
    2  unknown vendors   what share of invoices comes from vendors not in the training data?
    3  flag rate         has the share of invoices the model holds moved, up OR down?
    4  match rules       has the share the match rules hold moved? They are the fallback, so they must be healthy too
    5  clerk overrides   are clerks releasing more of the model's flags than before?
Checks 1 to 4 need no answers, so they work the day a batch arrives. Check 5 needs the clerk decision log and is
GREY without one. An alert says "look here", not "retrain".

"Override" = the clerk rejects the model's FLAG and pays the invoice ("approve" in the clerk app). In the app, the
Reject button means "return the invoice to the supplier", which AGREES with the model, so it is not counted.

    python notebooks/10_monitor.py                                  demonstration: the test set, next quarter, and
                                                                    next quarter with freight as its own field
    python notebooks/10_monitor.py batch.csv                        any prepared batch
    python notebooks/10_monitor.py batch.csv --decisions log.csv    with the clerk app's decision log

Every run saves one record to data/monitor_runs/, green results included, and never overwrites an earlier one.
The record holds the limits in force and fingerprints of the model, the batch and this script. These are ordinary
files that a person could still edit: real use needs storage the model owner cannot change.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from ap_match import match_rules

# ---------- Limits. RED is "beyond the limit". AMBER is an early warning ----------
THRESHOLD = 0.10                    # the model's threshold, chosen on Day 7
SHIFT = (0.10, 0.25)                # [Judgment] shift index: a common rule of thumb, not a law
UNKNOWN = (0.05, 0.10)              # share of invoices. Red limit set by the program manager
FLAG_MOVE = (0.025, 0.05)           # points up or down, for the model and for the match rules. Red limit approved by the sponsor
OVERRIDE_RISE = (0.03, 0.10)        # [Judgment] points up
MIN_DECISIONS = 30                  # fewer than this is too few to judge
COMMON = 0.05                       # a value held by 5%+ of training invoices (such as a 0 price gap) gets its own group

# The simulated clerk, for the demonstration only. [Judgment] right 95% of the time
CLERK_RIGHT, CLERK_SEED = 0.95, 10

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MODEL = ROOT / "models" / "classifier_v0.1.joblib"
RECORDS = DATA / "monitor_runs"
FEATURES = importlib.import_module("12_classifier").FEATURES


def status(value, limits):
    amber, red = limits
    return "RED" if value > red else "AMBER" if value > amber else "GREEN"


def shift_index(old, new):
    """Population stability index: how differently two sets of values spread over the same groups.
    0 = identical. Groups come from the training data only: each common value, ten equal slices of the rest, blanks."""
    old, new = old.astype(float), new.astype(float)
    share = old.value_counts(normalize=True)
    common = sorted(share[share >= COMMON].index)
    rest = old[~old.isin(common)].dropna()
    edges = np.unique(rest.quantile(np.arange(0.1, 1, 0.1))) if len(rest) else np.array([])

    def spread(values):
        group = pd.Series(np.searchsorted(edges, values), index=values.index).astype(object)
        for c in common:
            group[values == c] = f"exactly {c}"
        group[values.isna()] = "blank"
        return group.value_counts(normalize=True)
    a, b = spread(old).align(spread(new), fill_value=0)
    a, b = a.clip(lower=0.001), b.clip(lower=0.001)         # an empty group must not give an infinite score
    return float(((b - a) * np.log(b / a)).sum())


def flags(model, batch):
    return pd.Series(model.predict_proba(batch[FEATURES])[:, 1] >= THRESHOLD, index=batch.index)


def override_rate(decisions, flagged_ids):
    """Share of decided flags the clerk paid anyway. Returns the rate and how many decisions it rests on."""
    d = decisions[decisions["invoice_id"].isin(flagged_ids)]
    # The log keeps every click. Count each invoice once, by its last entry, and skip it if that was an undo
    if "decided_at_utc" in d:
        d = d.sort_values("decided_at_utc", kind="stable")
    d = d.drop_duplicates("invoice_id", keep="last")
    d = d[d["decision"].isin(["approve", "reject", "buyer"])]
    return (d["decision"] == "approve").mean(), len(d)


def simulated_decisions(flagged_ids, answers):
    """SIMULATED, not real clerk work: a careful clerk pays good invoices and stops bad ones, 95% of the time.
    It reads the answer key only to play the clerk. No check ever sees the key."""
    rng = np.random.default_rng(CLERK_SEED)
    good = answers.set_index("invoice_id")["is_exception"].reindex(flagged_ids).to_numpy() == 0
    pays = np.where(rng.random(len(good)) < CLERK_RIGHT, good, ~good)
    return pd.DataFrame({"invoice_id": list(flagged_ids), "decision": np.where(pays, "approve", "reject")})


def fingerprint(data):
    """A short code that changes if a single byte changes. Line endings are ignored, as in the sealed tests."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def result(name, batch, table, decisions_from):
    """What one batch showed, ready to save."""
    worst = next(s for s in ["RED", "AMBER", "GREEN"] if (table["status"] == s).any())
    return {"batch": name, "invoices": len(batch), "batch_fingerprint": fingerprint(batch.to_csv(index=False).encode()),
            "clerk_decisions": decisions_from, "overall": worst, "checks": table.to_dict("records")}


def save_record(results, folder):
    """One file per run. Mode "x" refuses to overwrite, so an earlier record cannot be replaced by accident."""
    now = datetime.now(timezone.utc)
    record = {"run_at_utc": now.isoformat(timespec="seconds"), "model": MODEL.stem,
              "model_fingerprint": hashlib.sha256(MODEL.read_bytes()).hexdigest(), "threshold": THRESHOLD,
              "limits_amber_red": {"input shift index": SHIFT, "unknown vendors": UNKNOWN, "flag rate, model and match rules": FLAG_MOVE,
                                   "override rise": OVERRIDE_RISE}, "minimum_decisions": MIN_DECISIONS,
              "monitor_fingerprint": fingerprint(Path(__file__).read_bytes()), "results": results}
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"monitor_{now:%Y%m%dT%H%M%S_%fZ}.json"
    with open(path, "x", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    print(f"\nRecord saved: {path}")


def monitor(name, batch, train, model, usual_override, decisions=None, note=""):
    """Run every check on one batch and print one line each. Returns the table."""
    absent = {"invoice_id", "vendor_id", *FEATURES} - set(batch)
    if absent or batch.empty:
        raise SystemExit(f"STOP: {name} is empty or has no {sorted(absent)}")
    rows = []
    for f in FEATURES:
        index = shift_index(train[f], batch[f])
        rows.append((f"Input: {f}", status(index, SHIFT), f"shift index {index:.2f}", f"over {SHIFT[1]}"))
    unknown = (~batch["vendor_id"].isin(train["vendor_id"])).mean()
    rows.append(("Unknown vendors", status(unknown, UNKNOWN), f"{unknown:.1%} of invoices", f"over {UNKNOWN[1]:.0%}"))

    held = flags(model, batch)
    for check, usual, now in [("Flag rate", flags(model, train).mean(), held.mean()),
                              ("Match-rule flag rate", match_rules(train).mean(), match_rules(batch).mean())]:
        move = now - usual
        rows.append((check, status(abs(move), FLAG_MOVE), f"{usual:.1%} -> {now:.1%} ({move * 100:+.1f} points)",
                     f"moves over {FLAG_MOVE[1] * 100:.0f} points"))

    rate, n = override_rate(decisions, batch.loc[held, "invoice_id"]) if decisions is not None else (None, 0)
    if n < MIN_DECISIONS:
        rows.append(("Clerk overrides", "GREY", f"only {n} decisions on flagged invoices", f"needs {MIN_DECISIONS}"))
    else:
        rise = rate - usual_override
        rows.append(("Clerk overrides", status(rise, OVERRIDE_RISE), f"{usual_override:.1%} -> {rate:.1%} ({rise * 100:+.1f} points)",
                     f"rises over {OVERRIDE_RISE[1] * 100:.0f} points"))

    table = pd.DataFrame(rows, columns=["check", "status", "result", "red when"])
    worst = next(s for s in ["RED", "AMBER", "GREEN"] if (table["status"] == s).any())
    print(f"\n{name}: {len(batch):,} invoices   OVERALL {worst}{note}")
    for r in table.itertuples(index=False):
        print(f"   {r[1]:<6} {r[0]:<31} {r[2]:<36} red when: {r[3]}")
    return table


def main():
    args = argparse.ArgumentParser(description="Compare a batch of invoices with the training data")
    args.add_argument("batch", nargs="?", help="a prepared batch (CSV)")
    args.add_argument("--decisions", help="the clerk app's decision log (CSV)")
    args.add_argument("--records", default=RECORDS, help="folder for the run records")
    args = args.parse_args()

    # The final model learned from both files together (12_classifier.py)
    train = pd.concat([pd.read_csv(DATA / "prepared" / f"{f}.csv") for f in ["train", "test"]], ignore_index=True)
    model = joblib.load(MODEL)
    ids = train.loc[flags(model, train), "invoice_id"]
    usual_override, _ = override_rate(simulated_decisions(ids, train), ids)
    print(f"Compared with {len(train):,} training invoices. Usual override rate {usual_override:.1%} is SIMULATED")

    if args.batch:
        log = pd.read_csv(args.decisions) if args.decisions else None
        batch = pd.read_csv(args.batch)
        table = monitor(Path(args.batch).stem, batch, train, model, usual_override, log)
        save_record([result(args.batch, batch, table, args.decisions or "none")], args.records)
        return
    results = []
    demo = {"TEST SET": "new_batch", "NEXT QUARTER": "next_quarter", "NEXT QUARTER, FREIGHT SEPARATE": "next_quarter"}
    for name, folder in demo.items():
        batch = pd.read_csv(DATA / folder / "prepared.csv")
        if "FREIGHT" in name:           # the same invoices, with the price gap on the goods price only
            fix = importlib.import_module("35_freight_fix")
            batch = fix.separate_freight(batch, pd.read_csv(DATA / folder / "invoices.csv", dtype={"invoice_number": str}),
                                         pd.read_csv(DATA / folder / "purchase_orders.csv"))
        key = pd.read_csv(DATA / folder / "answer_key.csv")
        key["is_exception"] = (key["true_cause"] != "clean").astype(int)
        decisions = simulated_decisions(batch.loc[flags(model, batch), "invoice_id"], key)
        table = monitor(name, batch, train, model, usual_override, decisions, "   (clerk decisions are SIMULATED)")
        results.append(result(name, batch, table, "SIMULATED"))
    save_record(results, args.records)


if __name__ == "__main__":
    main()
