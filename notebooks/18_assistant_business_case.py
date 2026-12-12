"""
New Phase I, step 5: does the AP exception assistant pay back?

Question: with about $10,000 a year of clerk time saved (step 3), do the
build and running costs pay back within three years? And what would have to
change for it to pay back?

All costs are estimates [Estimate]. Clerk time saved is treated as worth its
cost, which is generous: it is only cash if the hours go to something valued.

Run:
    .venv/Scripts/python.exe notebooks/18_assistant_business_case.py
"""
HOURLY_COST = 45
PAYBACK_YEARS = 3

# ---------- 1. Benefit, from steps 2 and 3 ----------
NET_MINUTES_SAVED = 2.7        # per exception, after the clerk checks the AI's work
EXCEPTIONS_A_YEAR = 4937       # after the process fixes, at most
EXCEPTIONS_NO_FIXES = 7043     # if the process fixes never happen

# ---------- 2. Costs [Estimate] ----------
BUILD = {
    "Read PO, bills, receipts and payments from Oracle": 18000,
    "Draft into email, with approve and send by a clerk": 10000,
    "Number check against Oracle and bank-detail flag": 5000,
    "Privacy, legal and security review": 4000,
    "Pilot setup and planted-error test": 3000,
}
RUNNING = {
    "AI usage (about 20,000 short requests a year)": 1000,
    "Support and monitoring (about 0.1 of an IT analyst)": 9000,
    "Planted-error tests and senior clerk reviews (about 6 hours a month)": 3200,
    "Retesting after provider model changes (about twice a year)": 2000,
}


def yearly_benefit(minutes, exceptions):
    return minutes * exceptions / 60 * HOURLY_COST


def show(title, items):
    print(title)
    for name, cost in items.items():
        print(f"  {name:<72} ${cost:>7,}")
    print(f"  {'Total':<72} ${sum(items.values()):>7,}\n")


build, running = sum(BUILD.values()), sum(RUNNING.values())
benefit = yearly_benefit(NET_MINUTES_SAVED, EXCEPTIONS_A_YEAR)
net = benefit - running

print("AP EXCEPTION ASSISTANT: BUSINESS CASE (synthetic data, estimates)\n")
show("One-time build", BUILD)
show("Running cost a year", RUNNING)

print(f"Benefit a year (clerk time, valued generously): ${benefit:>8,.0f}")
print(f"Running cost a year:                            ${running:>8,}")
print(f"Net a year:                                     ${net:>8,.0f}")
if net <= 0:
    print("Payback: never. The running cost alone is more than the benefit.")
else:
    print(f"Payback: {build / net:.1f} years")

# ---------- 3. What would have to change to pay back in three years ----------
needed = running + build / PAYBACK_YEARS          # yearly benefit required
value_per_minute = yearly_benefit(1, EXCEPTIONS_A_YEAR)
print(f"\nTO PAY BACK IN {PAYBACK_YEARS} YEARS the assistant needs ${needed:,.0f} a year of benefit:")
print(f"  at {EXCEPTIONS_A_YEAR:,} exceptions: {needed / value_per_minute:.1f} net minutes saved per exception "
      f"(we estimate {NET_MINUTES_SAVED}, of 10.8 left)")
print(f"  at {NET_MINUTES_SAVED} minutes saved: {needed / yearly_benefit(NET_MINUTES_SAVED, 1):,.0f} "
      f"exceptions a year ({needed / benefit:.1f} times our volume)")

no_fix = yearly_benefit(NET_MINUTES_SAVED, EXCEPTIONS_NO_FIXES)
print(f"\nIf the process fixes never happen: benefit ${no_fix:,.0f} a year, net ${no_fix - running:,.0f}")
