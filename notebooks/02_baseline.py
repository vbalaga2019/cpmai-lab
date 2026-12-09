"""
Baseline of invoice exceptions today, overall and by vendor size (synthetic data).

Question: how often do exceptions happen, what do they cost to review,
and how long do they delay payment, before any fix or model?
Change the assumptions in config/baseline_cost.toml, then run:
    python notebooks/02_baseline.py
Writes pm-artifacts/02-baseline.md and pm-artifacts/02-baseline.png.
"""
import tomllib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                    # draw to a file, no window
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "pm-artifacts"
SIZES = ["Small", "Medium", "Large"]

# ---------- 1. Assumptions you can change ----------
with open(ROOT / "config" / "baseline_cost.toml", "rb") as f:
    cfg = tomllib.load(f)
cost_per_exception = (cfg["share_worked"] * cfg["minutes_per_exception"] / 60
                      * cfg["loaded_hourly_cost"])   # averaged over worked and unworked

# ---------- 2. Data: one row per invoice, with its vendor size and hold ----------
invoices = pd.read_csv(DATA / "invoices.csv").merge(
    pd.read_csv(DATA / "vendors.csv")[["vendor_id", "vendor_size"]], on="vendor_id")
holds = pd.read_csv(DATA / "hold_history.csv", parse_dates=["hold_date", "release_date"])
holds["days_on_hold"] = (holds["release_date"] - holds["hold_date"]).dt.days
df = invoices.merge(holds[["invoice_id", "days_on_hold"]], on="invoice_id", how="left")
df["exception"] = df["days_on_hold"].notna()


# ---------- 3. The baseline for any group of invoices ----------
def baseline(group):
    """Scale one group to its share of the yearly invoices, then cost it."""
    annual_invoices = cfg["annual_invoices"] * len(group) / len(df)
    rate = group["exception"].mean()
    exceptions = annual_invoices * rate
    return pd.Series({
        "Share of invoices": len(group) / len(df),
        "Exception rate": rate,
        "Exceptions per month": exceptions / 12,
        "Review cost per year": exceptions * cost_per_exception,
        "Average delay (days)": group["days_on_hold"].mean(),   # measured, held invoices only
    })


table = pd.DataFrame({size: baseline(df[df["vendor_size"] == size]) for size in SIZES}).T
table.loc["All"] = baseline(df)
table["Share of review cost"] = table["Review cost per year"] / table.loc["All", "Review cost per year"]
print(table.round(3).to_string(), "\n")

# ---------- 4. Bar chart: review cost per year by vendor size ----------
BLUE, INK, MUTED = "#257de0", "#191919", "#666666"   # one series, one color
costs = table.loc[SIZES, "Review cost per year"]
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
bars = ax.bar(SIZES, costs, color=BLUE, width=0.55)
for bar, size in zip(bars, SIZES):
    ax.annotate(f"${costs[size]:,.0f}\n{table.loc[size, 'Share of review cost']:.0%} of total",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 4), textcoords="offset points", ha="center", va="bottom",
                color=INK, fontsize=10)
ax.set_title(f"Manual review cost per year by vendor size\n"
             f"Total ${table.loc['All', 'Review cost per year']:,.0f}, synthetic data, estimated costs",
             loc="left", color=INK, fontsize=11)
ax.set_ylim(0, costs.max() * 1.25)
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(MUTED)
ax.tick_params(colors=MUTED, length=0)
fig.tight_layout()
fig.savefig(OUT / "02-baseline.png")

# ---------- 5. Summary for the sponsor ----------
rows = [f"| {name} | {r['Share of invoices']:.0%} | {r['Exception rate']:.1%} | "
        f"{r['Exceptions per month']:,.0f} | ${r['Review cost per year']:,.0f} | "
        f"{r['Share of review cost']:.0%} | {r['Average delay (days)']:.1f} |"
        for name, r in table.iterrows()]
rows[-1] = "| " + " | ".join(f"**{cell.strip()}**" for cell in rows[-1].strip("|").split("|")) + " |"
summary = f"""# Baseline: Invoice Exceptions Today

> **Practice case.** The company is fictional and the data is synthetic. Rates and delays are counted from {len(df):,} synthetic invoices. Costs use the estimates below.

## By vendor size

| Vendor size | Share of invoices | Exception rate | Exceptions per month | Review cost per year | Share of cost | Average delay (days) |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

![Manual review cost per year by vendor size](02-baseline.png)

## Assumptions

| Assumption | Value | Confirm with |
|---|---|---|
| Invoices per year | {cfg['annual_invoices']:,} | Given |
| Exceptions someone works | {cfg['share_worked']:.0%} | AP Manager |
| Minutes per exception worked | {cfg['minutes_per_exception']} | AP Manager |
| Loaded hourly cost | ${cfg['loaded_hourly_cost']} | Finance Controller |

- Each vendor size keeps its current share of invoices when scaled to {cfg['annual_invoices']:,} a year.
- The same share of exceptions is worked for every vendor size, because Oracle does not record which holds were really chased.
- Average delay is measured from hold to release, in calendar days, for held invoices only. It is not costed in dollars.
- Review cost is staff capacity, not cash, unless it reduces overtime, temporary staff or hiring.

Assumptions are in `config/baseline_cost.toml`. Rerun `python notebooks/02_baseline.py` after changing them.
"""
(OUT / "02-baseline.md").write_text(summary, encoding="utf-8")
print(f"Saved {OUT / '02-baseline.md'} and {OUT / '02-baseline.png'}")
