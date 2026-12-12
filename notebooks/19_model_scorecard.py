"""
Day 6: one scorecard for the match rules and classifier v0.1 (synthetic data).

Both are scored on the SAME 5,000 new invoices, so the numbers can be compared.
Two kinds of mistake, because they hurt different people:
  - missed exception: hurts us (we may overpay)
  - false alarm: hurts the supplier (a clean invoice sits on hold and is paid late)
Supplier size is NOT a model input. It is brought back here only to check fairness.
Run after 12_classifier.py:
    python notebooks/19_model_scorecard.py
"""
import importlib.util
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
NEW = ROOT / "data" / "new_batch"

# Reuse the exact rules and feature list from 12_classifier.py, so nothing drifts
spec = importlib.util.spec_from_file_location("clf", ROOT / "notebooks" / "12_classifier.py")
clf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clf)


def score(df, flagged):
    """Count both mistakes, with the invoice dollars behind them."""
    real = df["is_exception"] == 1
    missed, false_alarm = real & ~flagged, ~real & flagged
    return {
        "invoices": len(df),
        "exceptions": int(real.sum()),
        "missed": int(missed.sum()),
        "missed $": df.loc[missed, "invoice_amount"].sum(),
        "clean": int((~real).sum()),
        "false alarms": int(false_alarm.sum()),
        "false alarm rate": false_alarm.sum() / max((~real).sum(), 1),   # share of CLEAN invoices held
        "false alarm $": df.loc[false_alarm, "invoice_amount"].sum(),
    }


def main():
    new = pd.read_csv(NEW / "prepared.csv")
    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")
    flags = {"Match rules": clf.match_rules(new),
             "Classifier v0.1": pd.Series(model.predict(new[clf.FEATURES]) == 1, index=new.index)}

    # 1. Same invoices, both mistakes, in dollars
    print(f"1. SAME {len(new):,} NEW INVOICES, {int(new['is_exception'].sum())} real exceptions\n")
    overall = pd.DataFrame({name: score(new, f) for name, f in flags.items()}).T
    print(overall[["missed", "missed $", "false alarms", "false alarm rate", "false alarm $"]]
          .to_string(formatters={"missed $": "${:,.0f}".format, "false alarm $": "${:,.0f}".format,
                                 "false alarm rate": "{:.2%}".format}))

    # 2. Fairness: the same mistakes, split by supplier size
    print("\n2. BY SUPPLIER SIZE (size is not a model input)\n")
    rows = []
    for name, f in flags.items():
        for code, size in [(1, "Small"), (2, "Medium"), (3, "Large")]:   # prepared file stores size as 1-3
            part = new["vendor_size"] == code
            rows.append({"who": name, "size": size, **score(new[part], f[part])})
    by_size = pd.DataFrame(rows).set_index(["who", "size"])
    by_size["miss rate"] = by_size["missed"] / by_size["exceptions"].clip(lower=1)
    print(by_size[["invoices", "exceptions", "missed", "miss rate", "clean", "false alarms", "false alarm rate"]]
          .to_string(formatters={"miss rate": "{:.1%}".format, "false alarm rate": "{:.2%}".format}))


if __name__ == "__main__":
    main()
