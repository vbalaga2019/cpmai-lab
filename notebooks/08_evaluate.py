"""
Day 7: what is the Day 5 model worth in dollars, at each threshold? (synthetic data)

The model gives each invoice a probability of being an exception. We hold it when that is at or above a threshold.
This script prices every cell of the confusion matrix, scales it to a year, and compares it with today's process:
the Day 2 match rules, on the SAME invoices, at the SAME prices.

Note: these 5,000 invoices were used before (Days 5 and 6), so this is a development result, not a final test.
Run after 12_classifier.py:
    python notebooks/08_evaluate.py
"""
import importlib
import tomllib
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")                       # draw to a file, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ap_match import match_rules

ROOT = Path(__file__).resolve().parent.parent
CHART = ROOT / "pm-artifacts" / "08-savings-by-threshold.png"
FEATURES = importlib.import_module("12_classifier").FEATURES     # same facts the model was trained on

# ---------- 1. Dollar values ----------
with open(ROOT / "config" / "baseline_cost.toml", "rb") as f:
    cfg = tomllib.load(f)                   # the Day 2 assumptions
REVIEW = cfg["minutes_per_exception"] / 60 * cfg["loaded_hourly_cost"]      # $11.25

MISS_COST = 200          # agreed Dec 17: typical loss on a missed exception, half recovered later (estimate)
MISS_COST_STRESS = 710   # the same, using average instead of typical losses
RUNNING_COST = 15_000    # yearly cost to run a model (estimate from the Day 5 memo). The $50,000 build is NOT included

# Cost of ONE invoice in each cell of the confusion matrix
COST = {
    "caught": REVIEW * cfg["share_worked"],   # Day 2 baseline: a clerk works 65% of real exceptions
    "missed": MISS_COST,
    "false_alarm": REVIEW,                    # every needless hold is reviewed
    "passed": 0,                              # the rules already pass good invoices, so no extra saving
}
THRESHOLDS = np.arange(0.10, 0.901, 0.05).round(2)


def cells(real, held):
    """Count the four cells of the confusion matrix."""
    return {"caught": int((real & held).sum()), "missed": int((real & ~held).sum()),
            "false_alarm": int((~real & held).sum()), "passed": int((~real & ~held).sum())}


def yearly_cost(counts, scale, cost=COST):
    """Dollars a year: count x price for each cell, scaled up to a year of invoices."""
    return sum(counts[cell] * cost[cell] for cell in cost) * scale


def main():
    # ---------- 2. Score the model and today's rules on the same invoices ----------
    df = pd.read_csv(ROOT / "data" / "new_batch" / "prepared.csv")
    real = df["is_exception"] == 1
    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")          # the Day 5 winner, a decision tree
    probability = model.predict_proba(df[FEATURES])[:, 1]
    scale = cfg["annual_invoices"] / len(df)                                 # 60,000 a year / 5,000 here = 12

    rules = cells(real, match_rules(df))
    today = yearly_cost(rules, scale)

    # ---------- 3. Net yearly savings at each threshold ----------
    rows = []
    for t in THRESHOLDS:
        c = cells(real, pd.Series(probability >= t, index=df.index))
        gross = today - yearly_cost(c, scale)
        stress = {**COST, "missed": MISS_COST_STRESS}
        rows.append({"threshold": t, **c, "gross": gross, "net": gross - RUNNING_COST,
                     "net_stress": yearly_cost(rules, scale, stress) - yearly_cost(c, scale, stress) - RUNNING_COST})
    table = pd.DataFrame(rows)

    # ---------- 4. Recommend: highest net savings. On a tie, the one nearest the break-even chance ----------
    break_even = REVIEW / MISS_COST          # hold when chance x $200 is more than the $11.25 review
    tied = table[np.isclose(table["net"], table["net"].max())]
    best = tied.loc[(tied["threshold"] - break_even).abs().idxmin()]
    precision = best["caught"] / (best["caught"] + best["false_alarm"])
    recall = best["caught"] / (best["caught"] + best["missed"])

    # ---------- 5. Report ----------
    print(f"{len(df):,} invoices, {real.sum()} real exceptions, scaled x{scale:.0f} to {cfg['annual_invoices']:,} a year\n")
    print("TODAY: Day 2 match rules")
    print(f"   Counts: {rules}")
    print(f"   Review of real exceptions ${rules['caught'] * COST['caught'] * scale:,.0f} a year "
          "(the Day 2 baseline said $79,238, from a different batch)")
    print(f"   Plus misses and false alarms: ${today:,.0f} a year\n")

    print("MODEL, by threshold (dollars a year, after running cost)")
    money = "${:,.0f}".format
    print(table.to_string(index=False, formatters={"threshold": "{:.2f}".format, "gross": money,
                                                   "net": money, "net_stress": money}))

    print(f"\nRECOMMENDED THRESHOLD: {best['threshold']:.2f}   ({len(tied)} of {len(table)} thresholds tie; "
          f"break-even chance is {break_even:.3f})")
    print(f"   Precision {precision:.1%}, recall {recall:.1%}")
    print("   Confusion matrix in dollars a year:")
    for cell in COST:
        print(f"   {cell:<12} {best[cell]:>6,.0f} invoices x ${COST[cell]:>6.2f} x {scale:.0f} = "
              f"${best[cell] * COST[cell] * scale:>9,.0f}")
    print(f"   Net savings against today: ${best['net']:,.0f} a year, before the one-time build")
    print(f"   Distinct probabilities the model gives: {sorted(set(probability.round(3).tolist()))}")

    # ---------- 6. Chart ----------
    BLUE, INK, MUTED = "#257de0", "#191919", "#666666"
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    ax.axhline(0, color=MUTED, linewidth=1)
    ax.text(0.9, 0, "Today's match rules = $0", color=MUTED, fontsize=9, ha="right", va="bottom")
    ax.plot(table["threshold"], table["net"], color=BLUE, linewidth=2, marker="o", markersize=5)
    ax.plot(best["threshold"], best["net"], "o", color=BLUE, markersize=10, markeredgecolor="white", markeredgewidth=2)
    label = f"-${-best['net']:,.0f}" if best["net"] < 0 else f"${best['net']:,.0f}"
    # If even the best threshold loses money, say so: "Recommended" would read as advice to accept a loss
    lead = "No threshold pays" if best["net"] < 0 else f"Recommended {best['threshold']:.2f}"
    ax.annotate(f"{lead}: {label} a year", (best["threshold"], best["net"]),
                xytext=(0, 12), textcoords="offset points", color=INK, fontsize=10)
    low, high = min(table["net"].min(), 0), max(table["net"].max(), 0)
    room = max(high - low, 1) * 0.25
    ax.set_ylim(low - room, high + room)
    ax.yaxis.set_major_formatter(lambda v, _: f"-${-v:,.0f}" if v < 0 else f"${v:,.0f}")
    ax.set_xticks(np.arange(0.1, 0.91, 0.1))
    ax.set_xlabel("Threshold: hold the invoice at or above this probability", color=MUTED)
    ax.set_title("Net annual savings of the Day 5 model against today's rules\n"
                 "Synthetic data, estimated costs, after $15,000 a year to run", loc="left", color=INK, fontsize=11)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, length=0)
    fig.tight_layout()
    fig.savefig(CHART)
    print(f"\nChart saved to {CHART.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
