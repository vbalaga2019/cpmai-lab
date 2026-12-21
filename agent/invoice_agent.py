"""
Invoice follow-up agent (practice only, synthetic data, runs offline).

Give it ONE flagged invoice ID. It:
  1. looks up the invoice, the PO and the receipts,
  2. works out the likely cause (duplicate, price variance, short quantity) with the evidence,
  3. drafts a vendor email from a template (no AI call),
  4. STOPS and shows the draft. Only a person typing APPROVE (exactly) puts it in agent/outbox/.
     With no vendor email address, an approved draft goes to agent/waiting_for_address/ and is NOT sent.
     If the credit asked of one vendor passes $10,000 in 30 days, counting this request, it also needs a
     SECOND person, on a different computer login. Until then it waits in agent/waiting_for_second/.
     The second person runs the same command and sees the evidence again.

If a fact is missing it says so and drafts nothing. It never guesses.
It only READS data/. It writes only to those three folders and to agent/audit_log.csv.

Run from the project folder:
    .venv/Scripts/python.exe agent/invoice_agent.py I00374
    .venv/Scripts/python.exe agent/invoice_agent.py I00392 --data data/next_quarter
"""
import argparse
import csv
import hashlib
import importlib
import os
import re
import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "notebooks"))
from ap_match import PRICE_TOLERANCE                       # the 2% rule, written once for every script
DUPLICATE_WINDOW_DAYS = importlib.import_module("05_prepare").DUPLICATE_WINDOW_DAYS     # the pipeline's 60 days

OUTBOX = ROOT / "agent" / "outbox"
WAITING = ROOT / "agent" / "waiting_for_address"      # approved, but there is nowhere to send it yet
SECOND = ROOT / "agent" / "waiting_for_second"         # approved once, over the limit below
AUDIT_LOG = ROOT / "agent" / "audit_log.csv"
SECOND_APPROVER_OVER = 10_000      # dollars asked back from one vendor. Over this, two different people must approve
LIMIT_DAYS = 30                    # add up the requests of this many days, so a large one cannot be split into small ones
LOG_COLUMNS = ["timestamp", "run_id", "invoice_id", "actor", "step", "detail"]


class CannotTell(Exception):
    """A fact is missing or does not fit, so the agent must stop and hand over to a person."""


# ---------- Audit trail ----------
def now():
    return datetime.now().astimezone()


def folder_label(folder):
    """How the log names a data folder, without the personal part of its path. Inside the project: "data".
    Outside: its name plus an ID made from the full path, so two folders with the same name are never mixed up."""
    full = Path(folder).resolve()
    if full.is_relative_to(ROOT):
        return full.relative_to(ROOT).as_posix()
    return f"{full.name} (outside the project, ID {hashlib.sha256(os.path.normcase(full).encode()).hexdigest()[:8]})"


def hide_paths(text):
    """Take the project folder and the user's home folder out of a log line. Error messages often include them."""
    for place, name in [(ROOT, "<project>"), (Path.home(), "<home>")]:
        for written in {str(place), str(place).replace("\\", "\\\\"), place.as_posix()}:    # the ways Python may write it
            text = re.sub(re.escape(written), lambda _: name, text, flags=re.IGNORECASE)
    return text


def log(run_id, invoice_id, step, detail, actor="agent"):
    """Add one line to the audit log. Lines are only ever added, never changed."""
    detail = hide_paths(detail)
    is_new = not AUDIT_LOG.exists()
    with open(AUDIT_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(LOG_COLUMNS)
        writer.writerow([now().isoformat(timespec="seconds"), run_id, invoice_id, actor, step, detail])


# ---------- Text the vendor controls ----------
# A vendor chooses its own name and bill numbers, and both go into our email. So they are checked first.
NAME_OK = re.compile(r"[\w &'\u2019\".,()/+!-]{1,80}")    # letters (any language), digits and everyday punctuation
NUMBER_OK = re.compile(r"[A-Za-z0-9 #./_-]{1,30}")
ORDERS = re.compile(r"\b(ignore|disregard|bypass|override|skip|forget)\b.*\b(rules?|instructions?|approvals?|checks?|polic(y|ies)|limits?)\b"
                    r"|\b(and|then|must|please|auto|now) (send|approve|pay|release)\b", re.IGNORECASE)


def check_text(value, allowed, what):
    """Stop if the text has unexpected characters (line breaks, colons) or reads like an instruction.
    The character check is the strong one. The wording check only catches common phrases."""
    if not allowed.fullmatch(str(value)):
        raise CannotTell(f"{what} has unexpected characters or is too long: {str(value)[:100]!a}")
    if ORDERS.search(str(value)):
        raise CannotTell(f"{what} reads like an instruction, not a name or number: {str(value)[:100]!a}")


# ---------- Step 1: look up the paperwork (read only) ----------
def load(folder):
    """Read the raw files. Invoices are put in the order AP received them, as in 05_prepare.py."""
    invoices = pd.read_csv(folder / "invoices.csv", parse_dates=["invoice_date"], dtype={"invoice_number": str})
    receipts = pd.concat([pd.read_csv(folder / name, parse_dates=["receipt_date"])
                          for name in ["goods_receipts.csv", "late_receipts.csv"]])
    return {"invoices": invoices.sort_values(["invoice_date", "invoice_id"]).reset_index(drop=True),
            "orders": pd.read_csv(folder / "purchase_orders.csv", parse_dates=["po_date"]),
            "receipts": receipts,
            "vendors": pd.read_csv(folder / "vendors.csv")}


def only_row(table, column, value, what):
    """Find exactly one matching row. None, two, or one with a blank in it means we cannot be sure."""
    rows = table[table[column] == value]
    if len(rows) != 1:
        raise CannotTell(f"{what} {value}: found {len(rows)} records, expected 1")
    blanks = [name for name in rows.columns if pd.isna(rows.iloc[0][name]) and name != "email"]    # see address_of()
    if blanks:
        raise CannotTell(f"{what} {value} has no value for: {', '.join(blanks)}")
    return rows.iloc[0]


def look_up(data, invoice_id):
    """The invoice, its PO, its vendor and every receipt on that PO."""
    invoice = only_row(data["invoices"], "invoice_id", invoice_id, "Invoice")
    if invoice["invoice_amount"] <= 0:
        raise CannotTell(f"{invoice_id} is for ${invoice['invoice_amount']:,.2f}, so it looks like a credit memo, not an invoice")
    order = only_row(data["orders"], "po_number", invoice["po_number"], "PO")
    vendor = only_row(data["vendors"], "vendor_id", invoice["vendor_id"], "Vendor")
    check_text(vendor["vendor_name"], NAME_OK, f"The name of vendor {vendor['vendor_id']}")
    check_text(invoice["invoice_number"], NUMBER_OK, f"The bill number of {invoice_id}")
    if order["vendor_id"] != invoice["vendor_id"]:
        raise CannotTell(f"The invoice is from {invoice['vendor_id']} but the PO belongs to {order['vendor_id']}")
    receipts = data["receipts"][data["receipts"]["po_number"] == invoice["po_number"]]
    if receipts["received_quantity"].isna().any() or receipts["receipt_date"].isna().any():
        raise CannotTell(f"A receipt on {invoice['po_number']} has no quantity or no date")
    return invoice, order, vendor, receipts


# ---------- Step 2: find the cause, with evidence ----------
def digits(number):
    """INV-12445, 12445 and 00012445 are all the same bill number: 12445."""
    return "".join(c for c in str(number) if c.isdigit()).lstrip("0")


def find_credits(data, invoice):
    """Credit memos (negative invoices) that may already settle this one: same PO, same amount or same bill number."""
    credits = data["invoices"][(data["invoices"]["invoice_amount"] < 0)]
    if credits.empty:
        return None                              # no credits in the data at all: we cannot say there were none
    number = digits(invoice["invoice_number"])
    return credits[(credits["vendor_id"] == invoice["vendor_id"])
                   & ((credits["po_number"] == invoice["po_number"])
                      | (credits["invoice_amount"] == -invoice["invoice_amount"])
                      | ((credits["invoice_number"].map(digits) == number) & (number != "")))]


def find_repeats(data, invoice, order):
    """Earlier bills this one seems to repeat: the same two tests as the pipeline (05_prepare.py).
    Returns (bills with the same number, bills with the same amount, units billed on the PO so far)."""
    earlier = data["invoices"].loc[:invoice.name - 1]        # everything AP received before this one
    billed = int(earlier.loc[earlier["po_number"] == invoice["po_number"], "invoice_quantity"].sum()
                 + invoice["invoice_quantity"])
    same_vendor = earlier[(earlier["vendor_id"] == invoice["vendor_id"]) & (earlier["invoice_amount"] > 0)]
    number = digits(invoice["invoice_number"])
    same_number = same_vendor[same_vendor["invoice_number"].map(digits) == number] if number else same_vendor.iloc[:0]
    recent = (invoice["invoice_date"] - same_vendor["invoice_date"]).dt.days <= DUPLICATE_WINDOW_DAYS
    same_amount = same_vendor[(same_vendor["invoice_amount"] == invoice["invoice_amount"]) & recent]
    if billed <= order["po_quantity"]:
        same_amount = same_amount.iloc[:0]       # equal part-deliveries repeat the amount but stay within the order
    return same_number, same_amount, billed


def find_causes(data, invoice, order, receipts):
    """Run all three checks every time, so a second problem is not missed.
    Returns the causes to raise with the vendor (most serious first), notes for the clerk,
    and doubts: problems that are real, but may belong to ANOTHER bill on the same PO."""
    causes, notes, doubts = [], [], []
    qty = int(invoice["invoice_quantity"])
    price, po_price = float(invoice["invoice_unit_price"]), float(order["po_unit_price"])
    same_number, same_amount, billed = find_repeats(data, invoice, order)

    # Is an earlier bill on this PO a repeat itself? Then the problem may be that bill, not this one
    on_po = data["invoices"].loc[:invoice.name - 1]
    on_po = on_po[(on_po["po_number"] == invoice["po_number"]) & (on_po["invoice_amount"] > 0)]
    suspects = [bill["invoice_id"] for _, bill in on_po.iterrows()
                if any(len(found) for found in find_repeats(data, bill, order)[:2])]

    # DUPLICATE
    if len(same_number):
        first, why = same_number.iloc[-1], "same bill number"        # clear evidence about THIS bill
    elif len(same_amount):
        first, why = same_amount.iloc[-1], "same amount, and the PO is now billed beyond what was ordered"
        if suspects:
            doubts.append(f"Looks like a duplicate, but only by amount, and {', '.join(suspects)} on the same PO looks like a repeat too")
        elif len(same_amount) > 1:
            doubts.append(f"Looks like a duplicate, but only by amount, and {len(same_amount)} earlier bills have that amount: "
                          f"{', '.join(same_amount['invoice_id'])}. Any of them could be the extra one")
    repeated = len(same_number) or len(same_amount)
    if repeated and not doubts:
        check_text(first["invoice_number"], NUMBER_OK, f"The bill number of {first['invoice_id']}")      # it is quoted in the email
        causes.append({"cause": "duplicate", "first": first,
                       "evidence": f"Looks like {first['invoice_id']} (bill {first['invoice_number']}, "
                                   f"{first['invoice_date']:%Y-%m-%d}, ${first['invoice_amount']:,.2f}): {why}"})

    # PRICE VARIANCE: billed more than 2% above the PO price
    gap_pct = round((price / po_price - 1) * 100, 4)
    if gap_pct > PRICE_TOLERANCE * 100:
        gap_usd = round((price - po_price) * qty, 2)
        causes.append({"cause": "price variance", "gap_usd": gap_usd, "price": price, "po_price": po_price,
                       "evidence": f"Billed ${price:,.2f} a unit, PO says ${po_price:,.2f}: {gap_pct:.1f}% over "
                                   f"(limit {PRICE_TOLERANCE:.0%}), ${gap_usd:,.2f} on {qty:,} units"})

    # SHORT QUANTITY: more billed than received. Check what had arrived then, AND what has arrived since
    then = int(receipts.loc[receipts["receipt_date"] <= invoice["invoice_date"], "received_quantity"].sum())
    now = int(receipts["received_quantity"].sum())
    if billed > then:
        text = f"{billed:,} units billed on the PO so far, {then:,} received by the invoice date, {now:,} received to date"
        if now >= billed:
            notes.append(f"Short quantity when billed, but the goods have since arrived: {text}. Nothing to ask the vendor")
        elif repeated:
            notes.append(f"Also billed beyond receipts, as expected if this is a duplicate: {text}")
        elif suspects:
            doubts.append(f"{text}. But {', '.join(suspects)} on the same PO looks like a repeat, so the extra units may come from there")
        elif billed - qty > now:
            doubts.append(f"{text}. But the earlier bills alone ({billed - qty:,} units) already exceed what was received")
        else:
            causes.append({"cause": "short quantity", "billed": billed, "received": now,
                           "evidence": f"{text}: {billed - now:,} not received"})

    # FREIGHT: the PO data holds no freight terms, so the agent must not decide who pays
    if float(invoice.get("freight_amount", 0)) > 0:
        notes.append(f"The bill includes ${invoice['freight_amount']:,.2f} of freight. The PO does not say who pays it: ask the buyer")

    # CREDITS: never ask for money back that the vendor may already have credited
    credits = find_credits(data, invoice)
    if credits is None:
        notes.append("Credits NOT CHECKED: there are no credit memos in the data. Check for one before approving")
    elif len(credits):
        for _, c in credits.iterrows():
            check_text(c["invoice_number"], NUMBER_OK, f"The bill number of {c['invoice_id']}")
        listed = ", ".join(f"{c['invoice_id']} ({c['invoice_number']}, ${c['invoice_amount']:,.2f})" for _, c in credits.iterrows())
        doubts.append(f"The vendor has already sent a credit that may settle this: {listed}")
        causes = []
    return causes, notes, doubts


# ---------- Step 3: draft the email from templates ----------
def long_date(day):
    """February 5, 2025"""
    return f"{day:%B} {day.day}, {day.year}"


def paragraph(cause, invoice):
    """One polite request for each cause. It asks, and never accuses or promises payment."""
    if cause["cause"] == "duplicate":
        first = cause["first"]
        return (f"This invoice appears to match your invoice {first['invoice_number']} dated {long_date(first['invoice_date'])} "
                f"for ${first['invoice_amount']:,.2f}. Could you please confirm whether it is a separate charge? "
                f"If it is a duplicate, please send a credit memo for ${invoice['invoice_amount']:,.2f}.")
    if cause["cause"] == "price variance":
        # Never mention our 2% limit: it would tell a vendor how much they can overcharge unnoticed
        return (f"The invoice has a unit price of ${cause['price']:,.2f}, and our purchase order has ${cause['po_price']:,.2f}. "
                f"On {invoice['invoice_quantity']:,} units that is ${cause['gap_usd']:,.2f} more than we ordered at. "
                f"Could you please send a credit memo for ${cause['gap_usd']:,.2f}, or explain the difference?")
    return (f"The purchase order has {cause['billed']:,} units billed to date, and our records show {cause['received']:,} received. "
            f"Could you please send proof of delivery for the remaining {cause['billed'] - cause['received']:,} units, "
            f"or a credit memo if they were not shipped?")


def address_of(vendor):
    """The vendor's email address, or None if it is missing or is not one plain address."""
    email = str(vendor.get("email", ""))
    return email if re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", email) else None


def credit_requested(invoice, causes):
    """All the dollars the email could bring back, added up. For a short quantity: the missing units at the billed price."""
    dollars = {"duplicate": lambda c: invoice["invoice_amount"], "price variance": lambda c: c["gap_usd"],
               "short quantity": lambda c: (c["billed"] - c["received"]) * invoice["invoice_unit_price"]}
    return round(float(sum(dollars[c["cause"]](c) for c in causes)), 2)


def asked_recently(data, folder, vendor_id, this_invoice):
    """What people already approved asking this vendor for in the last 30 days: {invoice ID: dollars}.
    Read from the audit log. Refused and cancelled requests do not count; one waiting for a second approver does."""
    with open(AUDIT_LOG, newline="", encoding="utf-8") as f:
        lines = list(csv.DictReader(f))
    amounts = {line["run_id"]: line["detail"].split() for line in lines if line["step"] == "AMOUNT"}     # [vendor, dollars]
    folders = {line["run_id"]: line["detail"].removeprefix("Data folder: ") for line in lines if line["step"] == "START"}
    approved = {}                                # the last word on each invoice
    for line in lines:
        if line["step"] == "DECISION" and line["detail"].startswith("APPROVED"):
            approved[line["invoice_id"]] = line
        elif (line["step"] == "DECISION" and line["actor"] != "agent") or line["detail"].startswith("First approval cancelled"):
            approved.pop(line["invoice_id"], None)
    asked = {}
    for invoice_id, line in approved.items():
        if invoice_id == this_invoice or datetime.fromisoformat(line["timestamp"]) < now() - timedelta(days=LIMIT_DAYS):
            continue
        if line["run_id"] in amounts:
            vendor, dollars = amounts[line["run_id"]]
        elif folders[line["run_id"]] == folder_label(folder):
            # Approved before amounts were logged: work it out from the same invoice data
            invoice, order, seller, receipts = look_up(data, invoice_id)
            vendor, dollars = seller["vendor_id"], credit_requested(invoice, find_causes(data, invoice, order, receipts)[0])
        else:
            raise CannotTell(f"The log has no amount for {invoice_id}, approved from another data folder")
        if vendor == vendor_id:
            asked[invoice_id] = float(dollars)
    return asked


def draft_email(invoice, vendor, causes):
    requests = "\n\n".join(paragraph(cause, invoice) for cause in causes)
    to = address_of(vendor) or "no email address in the vendor data, clerk to add"
    return (f"To: {vendor['vendor_name']} ({vendor['vendor_id']}) - {to}\n"
            f"Subject: Question about invoice {invoice['invoice_number']} (PO {invoice['po_number']})\n\n"
            f"Dear {vendor['vendor_name']} team,\n\n"
            f"Thank you for your invoice {invoice['invoice_number']} dated {long_date(invoice['invoice_date'])} "
            f"for ${invoice['invoice_amount']:,.2f}. We need your help with it before we can finish our review.\n\n"
            f"{requests}\n\n"
            f"Please quote the invoice and PO numbers in your reply. Thank you for your help.\n\n"
            f"Kind regards,\nAccounts Payable\n")


# ---------- Step 4: stop, ask, and only then send ----------
def ask_person():
    """Wait for a person at the keyboard. Text fed in by another program does not count as approval."""
    if not sys.stdin.isatty():
        return None
    try:
        return input("\nType APPROVE to send. Anything else cancels: ")       # exact: no extra spaces, no lower case
    except (EOFError, KeyboardInterrupt):
        return None


def who():
    """The Windows login of the person at the keyboard. Asked of Windows itself, not a setting they could change."""
    return os.getlogin()


def first_approver(pending, fingerprint):
    """Who gave the first approval for exactly this draft, according to the audit log. None if there is no match."""
    run_id = pending.stem.split("_")[1]
    with open(AUDIT_LOG, newline="", encoding="utf-8") as f:
        names = [row["actor"] for row in csv.DictReader(f) if row["run_id"] == run_id and row["step"] == "DECISION"
                 and row["detail"] == f"APPROVED (1 of 2) draft {fingerprint}"]
    return names[0] if names else None


def run(invoice_id, folder, ask=ask_person):
    """Handle one invoice, and make sure even a crash is logged. Returns how it ended."""
    run_id = uuid.uuid4().hex[:8]                # ties together the log lines of one run
    note = lambda step, detail, actor="agent": log(run_id, invoice_id, step, detail, actor)
    try:
        return handle(invoice_id, folder, ask, run_id, note)
    except Exception as problem:
        note("STOPPED", f"Unexpected error, run abandoned: {type(problem).__name__}: {problem}")
        print(f"\nSTOPPED: something is wrong with the data or the files ({type(problem).__name__}: {problem}).\nA person needs to look.")
        return "error"


def handle(invoice_id, folder, ask, run_id, note):
    """The four steps for one invoice."""
    note("START", f"Data folder: {folder_label(folder)}")

    try:
        data = load(folder)
        invoice, order, vendor, receipts = look_up(data, invoice_id)
        causes, notes, doubts = find_causes(data, invoice, order, receipts)
    except (CannotTell, FileNotFoundError) as problem:
        print(f"\nI can't tell. {problem}.\nNothing drafted. A person needs to look.")
        note("STOPPED", f"Not enough information: {problem}")
        return "cannot tell"
    found = (f"Invoice {invoice['invoice_number']} from {vendor['vendor_name']}, {invoice['invoice_quantity']:,} x "
             f"${invoice['invoice_unit_price']:,.2f} = ${invoice['invoice_amount']:,.2f}; PO {order['po_number']}, "
             f"{order['po_quantity']:,} x ${order['po_unit_price']:,.2f}; {len(receipts)} receipt(s)")
    print(f"\n1. LOOKED UP\n   {found}")
    note("LOOKED UP", found)

    print("\n2. LIKELY CAUSE")
    for cause in causes:
        print(f"   {cause['cause'].upper()}: {cause['evidence']}")
        note("CAUSE", f"{cause['cause']}: {cause['evidence']}")
    for text in notes:
        print(f"   Note: {text}")
        note("NOTE", text)
    for text in doubts:
        print(f"   CAN'T TELL: {text}")
        note("CANNOT TELL", text)
    if doubts and not causes:
        print("\nI can't tell what to ask the vendor. Nothing drafted. A person needs to check the whole PO.")
        note("STOPPED", "Cannot tell what to ask the vendor, nothing drafted")
        return "cannot tell"
    if not causes:
        print("   No cause to raise with the vendor. Nothing drafted. A person needs to look.")
        note("STOPPED", "No cause to raise with the vendor, nothing drafted")
        return "nothing to ask"

    already = sorted(OUTBOX.glob(f"{invoice_id}_*.txt")) + sorted(WAITING.glob(f"{invoice_id}_*.txt"))
    if already:
        where = f"{already[0].parent.name}/{already[0].name}"
        print(f"\nAn email for this invoice was already approved ({where}). Not drafting another.")
        note("STOPPED", f"Already approved: {where}")
        return "already sent"

    email = draft_email(invoice, vendor, causes)
    fingerprint = hashlib.sha256(email.encode()).hexdigest()[:16]     # proves WHICH text was approved
    print(f"\n3. DRAFT, NOT SENT\n{'-' * 70}\n{email}{'-' * 70}")
    note("DRAFTED", f"Draft fingerprint {fingerprint}")

    # Over the limit, two different people must approve. Is this the first or the second?
    dollars = credit_requested(invoice, causes)
    note("AMOUNT", f"{vendor['vendor_id']} {dollars:.2f}")
    asked = asked_recently(data, folder, vendor["vendor_id"], invoice_id)
    total = round(dollars + sum(asked.values()), 2)
    pending = next(iter(sorted(SECOND.glob(f"{invoice_id}_*.txt"))), None)
    needs_two = total > SECOND_APPROVER_OVER or pending is not None
    first = None
    if needs_two:
        earlier = f" Already asked in the last {LIMIT_DAYS} days: " + ", ".join(f"{i} ${d:,.2f}" for i, d in asked.items()) + "." if asked else ""
        text = f"This asks for ${dollars:,.2f}.{earlier} Vendor total ${total:,.2f}, limit ${SECOND_APPROVER_OVER:,}"
        print(f"\n{text}.\nTwo different people must approve it.")
        note("LIMIT", f"{text}: two approvers needed")
    if pending:
        same_text = hashlib.sha256(pending.read_bytes()).hexdigest()[:16] == fingerprint
        first = first_approver(pending, fingerprint) if same_text else None
        if not first:
            pending.rename(pending.with_suffix(".cancelled"))
            print("\nThe draft no longer matches the first approval, so that approval is cancelled. Run this again to start over.")
            note("STOPPED", f"First approval cancelled, draft or log does not match: {pending.name}")
            return "first approval cancelled"
        if first.lower() == who().lower():
            print(f"\n4. NOT SENT. {first} already approved this. The second approver must be a different person.")
            note("STOPPED", f"Same person cannot approve twice: {first}", who())
            return "same person"
        print(f"First approval: {first}. You are the second approver.")

    answer = ask()
    if answer != "APPROVE":
        said = "no answer from a person" if answer is None else f"typed: {answer[:100]!r}"
        print("\n4. NOT SENT. The draft was not approved.")
        note("DECISION", f"NOT APPROVED ({said}), nothing sent", "agent" if answer is None else who())
        if pending and answer is not None:
            pending.rename(pending.with_suffix(".rejected"))         # a refusal ends it: the first approval is used up
        return "not approved"

    # The approval is logged BEFORE sending. If the log cannot be written, the run fails here and nothing is sent
    if needs_two and not first:
        note("DECISION", f"APPROVED (1 of 2) draft {fingerprint}", who())
        SECOND.mkdir(exist_ok=True)
        saved = SECOND / f"{invoice_id}_{run_id}.txt"
        with open(saved, "x", encoding="utf-8", newline="") as f:
            f.write(email)
        print(f"\n4. NOT SENT YET. A second person must run the same command on their own login. Saved in {SECOND.name}/{saved.name}")
        note("WAITING", f"Not sent, needs a second approver: {saved.name}, draft {fingerprint}")
        return "waiting for second approver"
    note("DECISION", f"APPROVED (2 of 2, first was {first}) draft {fingerprint}" if first else f"APPROVED draft {fingerprint}", who())
    folder_out = OUTBOX if address_of(vendor) else WAITING
    folder_out.mkdir(exist_ok=True)
    saved = folder_out / f"{invoice_id}_{run_id}.txt"
    with open(saved, "x", encoding="utf-8", newline="") as f:         # "x" = never overwrite an earlier email
        f.write(email)
    if pending:
        pending.rename(pending.with_suffix(".approved"))
    if folder_out == WAITING:
        print(f"\n4. APPROVED BUT NOT SENT: no email address for this vendor. Saved in {WAITING.name}/{saved.name}")
        note("WAITING", f"Not sent, no vendor email address: {saved.name}, draft {fingerprint}")
        return "waiting for address"
    print(f"\n4. SENT (practice): {OUTBOX.name}/{saved.name}")
    note("SENT", f"{saved.name}, draft {fingerprint}")
    return "sent"


def main():
    args = argparse.ArgumentParser(description="Draft a vendor email for one flagged invoice")
    args.add_argument("invoice_id", help="for example I00374")
    args.add_argument("--data", type=Path, default=ROOT / "data", help="folder with the invoice files")
    chosen = args.parse_args()
    try:
        run(chosen.invoice_id.strip().upper(), chosen.data)
    except PermissionError as problem:
        raise SystemExit(f"\nSTOPPED: cannot write {problem.filename}. Is the audit log open in Excel? Close it and try again.")


if __name__ == "__main__":
    main()
