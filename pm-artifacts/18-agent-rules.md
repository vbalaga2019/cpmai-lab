# Agent Rules: Invoice Follow-up Agent

**For:** the sponsor, the Controller and the AP process owner
**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-19
**Status:** Practice only, synthetic data. The agent is not connected to email or the ERP. The rules in sections 1 to 3 are built. The sponsor approved the changes in section 4, including the code bypass control, **as a design** on 2026-12-19 (practice role). **None of them is built**
**Related:** [The agent](../agent/invoice_agent.py) | [Incident runbook](16-incident-runbook.md) | [Deployment and support plan](13-deployment-and-support-plan.md)

**In one sentence:** the agent gathers evidence and drafts an email; people decide, and nothing is released without a typed approval.

**Risk opinion (role play): not ready for real vendors.** The approval rules are sound on paper. All three weak points in section 4 let someone get around them today.

## 1. What the agent may do

| Action | Agent | Person |
|---|---|---|
| Look up the invoice, PO, receipts and vendor | Alone, read only | - |
| Name the likely cause, with evidence | Alone | Checks it |
| Draft an email from a template | Alone | Reads it |
| Release the email | **Never alone** | Types `APPROVE` exactly |
| Change invoice data, release a hold, pay, or change vendor or bank details | **Never.** It has no such function | Outside this agent |

## 2. When it needs two people

A second approver, on a different computer login, is needed when the credit asked of one vendor passes **$10,000 in 30 days**, counting this request. If the draft changes between the two approvals, the first is cancelled.

## 3. When it must stop

- A record is missing, or does not match the PO.
- It cannot tell which bill on the PO is wrong.
- The vendor has already sent a credit that may settle the invoice.
- A vendor name or bill number has odd characters, or reads like an instruction.
- The data is broken. The reason is logged and nothing is released.

Every step is logged: time, invoice, who, what, dollars and a fingerprint of the exact draft.

## 4. Risk review: the three weakest points (role play, 2026-12-19)

Each was tested on a separate copy of the log and folders. The practice evidence was not touched.

| # | Weak point | What the test showed | Rating |
|---|---|---|---|
| 1 | **The people being controlled can edit the evidence.** The log is an ordinary file, and the agent relies on it for the 30-day total and for who approved first | Deleting one request from the log let the second half of a split request through with one approver. Changing one name in the log let the same person approve twice | **High** |
| 2 | **The rules check that someone approved, not that they were allowed to, or that they looked** | A made-up login, `summer.intern`, approved a request. Two made-up logins approved a $12,557.80 one. No approval in the practice log gives a reason, and all five decisions fall in the same second | **High** |
| 3 | **The vendor's address is added after approval, outside every control** | No vendor has an email address. Changing the address in an approved draft left no trace in the log. A real email could go to an impostor, with prices and invoice details | **High** |

**Why these three come first:** each one gets around several rules at once. Adding more rules to the agent would not help until they are closed.

### Changes approved as a design (2026-12-19), not built

| # | Change | Where it is enforced | Owner | Proof it works |
|---|---|---|---|---|
| 1a | Store the log where AP staff and the agent can add lines but not change or delete them | **Outside the agent** | IT support | Someone tries to edit and delete a line, and fails |
| 1b | Until then, link each log line to the one before, so an edit shows. The agent stops if the links are broken. This finds careless edits, not someone who rebuilds the whole file | Agent | Model owner | Repeat both tests above; the agent must stop |
| 2a | Keep a list of approved approvers, each with a dollar limit. Anyone else is refused | Agent, with the list owned by the Controller | Controller | An unlisted login is refused and logged |
| 2b | Show every bill and receipt on the PO before asking, and require a short reason with each approval | Agent | AP process owner | No approval can be saved without a reason |
| 2c | Each month, slip in a few drafts that are wrong on purpose and count how many are caught | **Outside the agent** | Internal audit | Monthly count to the sponsor |
| 3a | Take the address only from the vendor master. No address means no approval is asked for | Agent and ERP | Data owner | A vendor with no address never reaches the approval step |
| 3b | Check the fingerprint again when the email is sent, address included | Email gateway | IT support | A changed draft is refused |
| 3c | A second person confirms any new or changed vendor address, by calling a number already on file | **Outside the agent** | Data owner | Sample of changes, each with a call record |

**2c is the one that measures people.** The other changes prove a step happened. Only this one shows whether approvers notice a bad draft.

### Other risks noted

- **Code bypass, open.** Anyone who can run or change the script can pass an approval in through code and skip the keyboard check. Claude entered the five practice decisions this way, on the user's instruction, and the log says so. Control, approved as a design on 2026-12-19 and not built: AP staff can use the agent but not change it or call its code, and IT support releases every change. Owner: IT support.
- Waiting 31 days, or using a second vendor record for the same company, gets around the 30-day total.
- The agent does not check that an invoice was flagged before it starts.
- Credits cannot be checked, because the data has none. The screen says so.
- A reworded instruction in a vendor name can still reach the draft.

## 5. Conditions before real use

1. Changes **1a, 2a, 2b, 3a, 3b and 3c** are in place and proven, and so is the **code bypass** control: AP staff cannot change the agent or call its code.
2. Real people have used the approval step, including two real logins for a request over the limit.
3. A way to stop the agent is named in the [incident runbook](16-incident-runbook.md), with who may use it.
4. A go/no-go decision is made by the sponsor. Finishing this list is not approval.

## Decisions needed

1. **Sponsor:** approve the changes in section 4 as a design. **Approved 2026-12-19.**
2. **Controller:** who is on the approver list, and with what limits?
3. **Controller:** confirm the $10,000 and 30-day limits. They are practice values.
4. **AP process owner:** who may stop the agent, at any hour?
