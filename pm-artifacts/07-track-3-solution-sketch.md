# Solution Sketch: Finding Steady Supplier Overcharges (Track 3)

**Methodology:** CPMAI Phase I, Business Understanding
**Date:** 2026-12-17
**Status:** Draft for review by the Oracle Lead and AP Manager
**Follows:** [Scope Statement](07-track-3-scope-statement.md)

> **Practice case.** The company is fictional and the data is synthetic. Nothing here connects to a live system. This sketch shows how the solution would fit into Oracle if it were real.

**Labels:** **[Judgment]** is a typical ERP pattern to confirm with the named owner. **[Proposed]** needs approval.

## The design in brief

Once a week, a read-only job compares the price on every passed invoice with its PO price and lists suppliers who repeatedly bill just under the 2% tolerance. An AP analyst checks each one against the contract. The practice model reads the same data and is scored beside the report, but **no one acts on its output**.

## Data flow

```mermaid
flowchart TD
    A["Oracle: invoices, POs, holds, suppliers"] -->|"Weekly, read-only"| B["Extract and completeness check"]
    B --> C["Price history by supplier"]
    C --> D["Supplier report (no AI)"]
    C -.-> E["Practice model (shadow only)"]
    D --> F["AP analyst checks the contract"]
    F -->|"Overcharge confirmed"| G["Procurement raises it with the supplier"]
    F -->|"Price is correct"| H["Close, and fix the PO price if it is wrong"]
    G --> I["Review log"]
    H --> I
    D -.-> J["Comparison: report against model"]
    E -.-> J
    I -.-> J
```

Solid lines are the working process. Dotted lines are the practice comparison.

## What each step does

| Step | What happens | Where it runs | Owner |
|---|---|---|---|
| **1. Extract** | Copies new invoices, PO prices and holds | Scheduled read-only query on Oracle | Oracle Lead |
| **2. Completeness check** | Ties invoice count and total amount to Oracle's invoice register. A mismatch stops the run | With the extract | Finance Controller |
| **3. Price history** | Works out how far each passed invoice is over or under its PO price. Held invoices are left out, because AP is already working them | Reporting database | Oracle Lead |
| **4. Supplier report** | Lists suppliers with 10 or more passed bills priced 1% to 2% over. Day 8 tests a cutoff based on share of bills | Existing reporting tool | AP Manager |
| **5. Practice model** | Ranks suppliers from the same price history. Results go to the project team only | Project workspace, outside Oracle | Project team |
| **6. Review** | Checks the contract price, then records the outcome and reason | Review log | AP analyst |
| **7. Follow-up** | Contacts the supplier about a confirmed overcharge | Existing process | Procurement |

**Why weekly?** The report took 3 to 7 months to list each supplier in our test, so running it daily would gain only a few days. The cutoff matters far more than the schedule.

## Integration points

Table names are typical for Oracle E-Business Suite **[Judgment]**. The Oracle Lead should confirm them.

| Connection | Data | Direction |
|---|---|---|
| Payables: AP_INVOICES_ALL, AP_INVOICE_LINES_ALL | Supplier, date, quantity, unit price, matched PO line | Read only |
| Purchasing: PO_HEADERS_ALL, PO_LINES_ALL, PO_LINE_LOCATIONS_ALL | PO price and date | Read only |
| Holds: AP_HOLDS_ALL | Which invoices were already held | Read only |
| Suppliers: AP_SUPPLIERS | Supplier number and name | Read only |
| Review log | Listed supplier, outcome, reason, reviewer, date | New, kept outside Oracle |

**Nothing is written back to Oracle.** The solution cannot hold an invoice, change a price or stop a payment. Any correction is made by a person through the normal Oracle process.

## Controls

| Risk | Control |
|---|---|
| **The PO price was changed after the invoice.** Oracle shows today's price, which can hide or invent an overcharge | Save the PO price with each weekly extract |
| **An honest supplier is accused** | A person checks the contract before anyone contacts the supplier |
| **Large suppliers are listed for sending more bills** | Show results by vendor size. Size is used for this check only, never to list a supplier |
| **The model influences a decision before it is approved** | Its output stays with the project team until a go at the Day 9 gate, and a separate approval after that |
| **Sensitive supplier data leaves Oracle** | Extract only the fields above. No bank details or tax IDs |

## If something fails

- **The extract fails or does not tie out:** the run stops and the last good report stays in use, marked with its date.
- **The report is wrong or unavailable:** payments are unaffected, because the match rules run separately in Oracle.
- **The model fails:** switch it off. Nothing depends on it.

## How this differs from the practice setup

| | Practice lab | If it were real |
|---|---|---|
| Data | Synthetic CSV files | Weekly Oracle extract |
| Report | Python script (`notebooks/24_supplier_report.py`) | Existing reporting tool |
| Model | Local computer | Approved, access-controlled workspace |
| Review log | Not built | Shared list or simple form |

## Decisions needed [Proposed]

1. **Oracle Lead:** can the weekly read-only extract include the PO price as it was on the invoice date?
2. **AP Manager:** AP reviews the listed suppliers (**decided 2026-12-17**). Still open: which analyst, and how soon after a supplier is listed?
3. **Procurement Manager:** who contacts the supplier when an overcharge is confirmed?
