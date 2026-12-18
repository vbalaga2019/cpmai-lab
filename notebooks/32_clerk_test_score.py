"""
Clerk exercise: score the 20-invoice disagreement test (synthetic data, practice only).

Reads the CSV downloaded from http://localhost:8000/?queue=test20 and compares each decision with
the right action fixed in data/clerk_test20_key.csv by 31_clerk_test_setup.py.

For each invoice: what the clerk did, what the model implied (it flagged all 20, so "do not pay yet"),
the right action, and who was right where the two disagreed. Also: seconds spent per decision,
measured as the gap since the previous decision, because a test worked at clicking speed proves nothing.

Scoring rules (fixed before the test):
    right action "approve"      -> correct only if Approve
    right action "not approve"  -> correct if Reject or Send to buyer
    right action "reject"       -> correct only if Reject (a duplicate should go back, not to the buyer)
    Only the latest decision per invoice counts; an Undo with no new decision counts as not decided.
    A file with no test decisions gets a clear message and no score.
    python notebooks/32_clerk_test_score.py C:/Users/<you>/Downloads/decisions-test20-2026-12-18.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
KEY = ROOT / "data" / "clerk_test20_key.csv"
TOO_FAST_SECONDS = 20       # [Judgment] under 20 seconds, nobody has checked the PO and receipt figures
NO_DECISIONS = ("No test decisions found in {path}, so there is no score.\n"
                "Decide the invoices at http://localhost:8000/?queue=test20, then download the CSV again.")


def latest_decisions(log):
    """One row per invoice: its last action. An undo leaves it undecided."""
    log = log.sort_values("decided_at_utc")
    last = log.groupby("invoice_id").tail(1)
    return last[last["decision"] != "undo"].set_index("invoice_id")


def correct(right, did):
    if pd.isna(did):
        return False
    if right == "approve":
        return did == "approve"
    if right == "reject":
        return did == "reject"
    return did in ("reject", "buyer")             # "not approve"


def main(csv_path):
    try:
        log = pd.read_csv(csv_path, parse_dates=["decided_at_utc"])
    except pd.errors.EmptyDataError:              # a completely blank file, without even a header row
        sys.exit(NO_DECISIONS.format(path=csv_path))
    key = pd.read_csv(KEY).set_index("invoice_id")
    log = log[log["invoice_id"].isin(key.index)]

    # No decisions means no test was recorded. Stop here: "0 of 20 right" would be a false result.
    if latest_decisions(log).empty:
        sys.exit(NO_DECISIONS.format(path=csv_path))

    # Seconds per decision: the gap since the previous action in the log (the first has none)
    times = log.sort_values("decided_at_utc")
    times["seconds"] = times["decided_at_utc"].diff().dt.total_seconds()
    seconds = times[times["decision"] != "undo"].groupby("invoice_id")["seconds"].last()

    did = latest_decisions(log)
    t = key.join(did[["decision", "reason"]]).join(seconds)
    t["clerk right"] = [correct(r, d) for r, d in zip(t["right_action"], t["decision"])]
    t["overruled model"] = t["decision"].eq("approve")           # the model flagged all 20: approving overrules it
    t["model right"] = t["right_action"] != "approve"           # the flag implies "do not pay yet"

    print(f"{t['decision'].notna().sum()} of {len(t)} invoices decided\n")
    show = t[["group", "right_action", "decision", "reason", "seconds", "clerk right"]]
    print(show.to_string(formatters={"seconds": lambda s: "-" if pd.isna(s) else f"{s:.0f}"}))

    print(f"\nClerk right: {t['clerk right'].sum()} of {len(t)}")
    print(f"Model right (its flag means 'do not pay yet'): {t['model right'].sum()} of {len(t)}")
    disagree = t[t["overruled model"] | (t["right_action"] == "approve")]
    print(f"\nWhere the clerk or the right answer disagreed with the model ({len(disagree)} invoices):")
    for name, part in [("clerk overruled the model, and was right", t["overruled model"] & t["clerk right"]),
                       ("clerk overruled the model, and was wrong", t["overruled model"] & ~t["clerk right"]),
                       ("clerk followed the model, and should have approved",
                        ~t["overruled model"] & (t["right_action"] == "approve"))]:
        print(f"   {name}: {int(part.sum())}")

    by_group = t.groupby("group")["clerk right"].agg(["sum", "count"])
    print("\nRight by kind of hold:\n" + by_group.rename(columns={"sum": "right", "count": "of"}).to_string())

    timed = t["seconds"].dropna()
    if len(timed):
        print(f"\nTime per decision: median {timed.median():.0f} s; "
              f"{(timed < TOO_FAST_SECONDS).sum()} of {len(timed)} under {TOO_FAST_SECONDS} s (too fast to have checked)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Give the downloaded CSV: python notebooks/32_clerk_test_score.py <path to decisions-test20-....csv>")
    main(sys.argv[1])
