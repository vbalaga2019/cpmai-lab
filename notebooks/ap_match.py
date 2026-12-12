"""
The AP match rules, written ONCE. Every script that applies them imports them from here.

Why one place: the 2% price tolerance used to be typed into five scripts, and two of them
flagged ANY price gap over 2% (underbilling too), while Oracle's match, and the other three,
hold only bills priced MORE than 2% over the PO. A benchmark must be the system we actually run.
Change a rule here, re-run the scripts, and every result moves together.
"""
PRICE_TOLERANCE = 0.02   # Oracle's match lets a bill through up to 2% above the PO price. Underbilling is not held


def over_price(invoice_unit_price, po_unit_price):
    """Price rule on raw prices: True where the bill is more than the tolerance above the PO price."""
    return invoice_unit_price > (po_unit_price * (1 + PRICE_TOLERANCE)).round(6)


def match_rules(df, hold_if_no_po=True):
    """The full match on prepared invoices (05_prepare.py columns): price over tolerance,
    billed more than received, a possible duplicate, or no PO."""
    flagged = ((df["price_variance_pct"] > PRICE_TOLERANCE * 100)
               | (df["quantity_variance"] > 0) | (df["possible_duplicate"] == 1))
    if hold_if_no_po:
        # A blank price variance means there was no PO to compare with. "Can't check" must never mean "fine"
        flagged = flagged | df["price_variance_pct"].isna()
    return flagged
