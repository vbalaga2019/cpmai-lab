"""
Step 4: baseline cost of invoice exceptions today (synthetic data).

Question: what do exceptions cost us a year before any fix or model?
Change the assumptions in config/baseline_cost.toml, then run:
    python notebooks/04_baseline_cost.py
"""
import tomllib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

# ---------- 1. Assumptions you can change ----------
with open(ROOT / "config" / "baseline_cost.toml", "rb") as f:
    cfg = tomllib.load(f)

# ---------- 2. Exception rate, counted from the data ----------
invoices = pd.read_csv(ROOT / "data" / "invoices.csv")
holds = pd.read_csv(ROOT / "data" / "hold_history.csv")
exception_rate = holds["invoice_id"].nunique() / len(invoices)


def baseline(minutes, hourly, days):
    """Yearly cost and delay for one set of assumptions."""
    exceptions = cfg["annual_invoices"] * exception_rate
    worked = exceptions * cfg["share_worked"]      # the rest clear without help
    hours = worked * minutes / 60
    return {
        "exceptions": exceptions,
        "worked": worked,
        "hours": hours,
        "cost": hours * hourly,
        "days": exceptions * days,                 # delay applies to every exception
    }


# ---------- 3. The baseline ----------
m, h, d = cfg["minutes_per_exception"], cfg["loaded_hourly_cost"], cfg["days_added_per_exception"]
base = baseline(m, h, d)

print("BASELINE COST OF INVOICE EXCEPTIONS (synthetic data, estimates)\n")
print(f"Invoices a year:          {cfg['annual_invoices']:>9,}")
print(f"Exception rate:           {exception_rate:>9.1%}   counted from {len(invoices):,} invoices")
print(f"Exceptions a year:        {base['exceptions']:>9,.0f}")
print(f"Worked by a clerk:        {base['worked']:>9,.0f}   {cfg['share_worked']:.0%} of exceptions")
print(f"Clerk hours a year:       {base['hours']:>9,.0f}   {m} minutes each")
print(f"Staff cost a year:       ${base['cost']:>9,.0f}   at ${h} an hour")
print(f"  per exception worked:  ${base['cost'] / base['worked']:>9,.2f}")
print(f"  per invoice:           ${base['cost'] / cfg['annual_invoices']:>9,.2f}")
print(f"Days on hold a year:      {base['days']:>9,.0f}   {d} days each, not costed in dollars")
print("Staff cost is capacity, not cash, unless it cuts overtime, temps or hiring.\n")

# ---------- 4. Low and high case, from the ranges in the config ----------
keys = ["minutes_per_exception", "loaded_hourly_cost", "days_added_per_exception"]
low = baseline(*[cfg["low"][k] for k in keys])
high = baseline(*[cfg["high"][k] for k in keys])
print("RANGE                       Low      Base      High")
print(f"Staff cost a year     ${low['cost']:>9,.0f} ${base['cost']:>9,.0f} ${high['cost']:>9,.0f}")
print(f"Days on hold a year    {low['days']:>9,.0f}  {base['days']:>9,.0f}  {high['days']:>9,.0f}")
for name in ["low", "high"]:
    case = cfg[name]
    print(f"{name.title()}: {case['minutes_per_exception']} minutes, ${case['loaded_hourly_cost']} an hour, "
          f"{case['days_added_per_exception']} days")
print()

# ---------- 5. Which assumption matters more? ----------
more_minutes = baseline(m + 5, h, d)["cost"] - base["cost"]
more_pay = baseline(m, h + 10, d)["cost"] - base["cost"]
print("WHAT IF")
print(f"  {m} to {m + 5} minutes:   +${more_minutes:,.0f} a year ({more_minutes / base['cost']:+.0%})")
print(f"  ${h} to ${h + 10} an hour:  +${more_pay:,.0f} a year ({more_pay / base['cost']:+.0%})")
