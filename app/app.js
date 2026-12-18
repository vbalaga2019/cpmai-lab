// AP review queue (practice app, synthetic data).
// Loads queue.json, lists flagged invoices with the most money at risk first (or grouped by supplier),
// shows the PO and receipt figures, and records each decision, with a reason code, in this browser.
// Decisions are always made one invoice at a time, even in the grouped view: no bulk approve or reject,
// because bulk clicks are how rubber-stamping starts.
//
// Decisions are kept as a log that is only ever added to: an Undo adds an "undo" row rather than
// erasing the earlier decision. That keeps a full audit trail, as the human-in-the-loop design asks.

// v2: "reject" now means return the invoice to the supplier, and every decision has a reason code.
// v1 decisions meant something different, so they are kept apart (still in the browser, not shown here).
// v11: ?queue=test20 opens a clerk test instead of the full queue. Only names on this list are accepted,
// and each test keeps its own decision log, so test clicks never mix with the real queue's decisions.
const QUEUES = { main: "queue.json", test20: "test20.json" };
const QUEUE_NAME = new URLSearchParams(location.search).get("queue") in QUEUES
  ? new URLSearchParams(location.search).get("queue") : "main";
const STORAGE_KEY = "cpmai-ap-decisions-v2" + (QUEUE_NAME === "main" ? "" : `-${QUEUE_NAME}`);

// The three actions a clerk can take, and the reason codes allowed for each
const ACTIONS = {
  approve: {
    label: "Approve",
    meaning: "release the hold and pay",
    reasons: {
      PRICE_AGREED: "Buyer confirmed the new price",
      RECEIPT_POSTED: "Goods now received in full",
      WITHIN_POLICY: "Within policy after review",
      OTHER: "Other",
    },
  },
  buyer: {
    label: "Send to buyer",
    meaning: "keep on hold and ask the buyer",
    reasons: {
      CONFIRM_PRICE: "Confirm price or amend the PO",
      CONFIRM_RECEIPT: "Confirm goods received",
      CONFIRM_BOTH: "Confirm price and receipt",
      OTHER: "Other",
    },
  },
  reject: {
    label: "Reject",
    meaning: "return the invoice to the supplier",
    reasons: {
      CREDIT_NEEDED: "Wrong price: request a credit or corrected invoice",
      NOT_DELIVERED: "Billed for goods not delivered",
      DUPLICATE: "Duplicate invoice",
      NO_PO: "No valid PO",
      OTHER: "Other",
    },
  },
};

// A track record built on fewer past flags than this gets a warning. [Judgment] 30 is a common rule of thumb
const MIN_PAST_CASES = 30;

let queue = null;            // the contents of queue.json
let log = loadLog();         // [{invoice_id, decision, reason_code, reason, decided_at, model, threshold}, ...]

// ---------- Saving and reading the decision log in this browser ----------
function loadLog() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
  } catch {
    return [];               // a damaged entry should not stop the page
  }
}

function saveLog() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(log));
}

// The latest decision for one invoice, or null if none (or if it was undone)
function currentDecision(invoiceId) {
  for (let i = log.length - 1; i >= 0; i--) {
    if (log[i].invoice_id === invoiceId) {
      return log[i].decision === "undo" ? null : log[i];
    }
  }
  return null;
}

// ---------- Times: UTC is the official audit time; local time is kept beside it ----------
// The clerk's time zone, for example "America/New_York"
const TIME_ZONE = Intl.DateTimeFormat().resolvedOptions().timeZone;

// Local time with its offset from UTC, for example 2026-12-17T22:39:17-05:00.
// Unlike toISOString (always UTC), this matches the clock the clerk saw, and still pins the exact moment.
function localIso(date) {
  const pad = (n) => String(Math.abs(Math.trunc(n))).padStart(2, "0");
  const offset = -date.getTimezoneOffset();                     // minutes ahead of UTC
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` +
    `T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}` +
    `${offset >= 0 ? "+" : "-"}${pad(offset / 60)}:${pad(offset % 60)}`;
}

// What the screen shows: local date and time with the zone name, for example 12/17/2026, 10:39:17 PM EST
function showTime(iso) {
  return new Date(iso).toLocaleString(undefined, { timeZoneName: "short" });
}

function record(invoice, decision, reasonCode) {
  const now = new Date();
  log.push({
    invoice_id: invoice.invoice_id,
    decision: decision,                                         // "approve", "buyer", "reject" or "undo"
    reason_code: reasonCode || "",
    reason: reasonCode ? ACTIONS[decision].reasons[reasonCode] : "",
    decided_at: now.toISOString(),                              // official audit time, UTC: 2026-12-18T03:39:17.104Z
    decided_at_local: localIso(now),                            // the clerk's clock when deciding: 2026-12-17T22:39:17-05:00
    time_zone: TIME_ZONE,                                       // recorded at decision time, in case the clerk travels
    model: queue.model,
    threshold: queue.threshold,
  });
  saveLog();
}

// ---------- Drawing the page ----------
const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const count = new Intl.NumberFormat("en-US");

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;   // textContent, never innerHTML
  if (className) node.className = className;
  return node;
}

function cell(row, text, className) {
  const td = el("td", text, className);
  row.appendChild(td);
  return td;
}

// A small table: PO, receipts and this bill, with any mismatch in red
function evidence(invoice) {
  const box = el("table", null, "evidence");
  const show = (v, fmt) => (v === null || v === undefined ? "none" : fmt(v));
  const priceOver = invoice.po_unit_price !== null && invoice.invoice_unit_price > invoice.po_unit_price;
  const shortThen = invoice.billed_to_date > invoice.received_to_date;   // short when the bill arrived
  const shortNow = invoice.billed_to_date > invoice.received_now;        // still short today

  // v9: red only when the gap breaks the match rule; a gap the rule allows is grey, so it does not look like an overcharge
  const gap = priceOver ? invoice.invoice_unit_price - invoice.po_unit_price : 0;
  const pct = priceOver ? (100 * gap) / invoice.po_unit_price : 0;
  const allowed = priceOver && pct <= queue.price_tolerance_pct;
  const priceClass = !priceOver ? "" : allowed ? "within" : "mismatch";

  const priceRow = el("tr");
  priceRow.append(el("th", "Unit price"),
    el("td", `PO ${show(invoice.po_unit_price, money.format)}`),
    el("td", `Billed ${money.format(invoice.invoice_unit_price)}`, priceClass));
  if (priceOver) {
    // v9: show the gap itself, so the clerk does not have to work it out before choosing a reason code
    const onInvoice = gap * invoice.invoice_quantity;
    priceRow.append(el("td",
      `Over by ${money.format(gap)} a unit (${pct.toFixed(1)}%), ${money.format(onInvoice)} on this invoice` +
      (allowed ? ` (within the ${queue.price_tolerance_pct}% allowed)` : ""),
      priceClass));
  }

  const qtyRow = el("tr");
  qtyRow.append(el("th", "Units on PO"),
    el("td", `Ordered ${show(invoice.po_quantity, count.format)}`),
    el("td", `Billed ${count.format(invoice.billed_to_date)}`, shortNow ? "mismatch" : ""),
    el("td", `Received by invoice date ${count.format(invoice.received_to_date)}`, shortThen ? "mismatch" : ""),
    el("td", `Received now ${count.format(invoice.received_now)}`, shortNow ? "mismatch" : "ok"));

  const rows = [priceRow, qtyRow];
  if (shortThen && !shortNow) {
    // The model flagged a shortage that later receipts have covered: likely ready to release
    const resolved = el("tr");
    const text = el("td", "Goods have arrived since the invoice: the quantity problem is resolved.", "ok");
    text.colSpan = 5;
    resolved.append(text);
    rows.push(resolved);
  }
  const note = el("tr");
  const noteCell = el("td", `This invoice: ${count.format(invoice.invoice_quantity)} units. ` +
    "Billed and received are totals on the PO.", "small");
  noteCell.colSpan = 5;
  note.append(noteCell);
  rows.push(note);

  box.append(...rows);
  return box;
}

function drawRow(invoice, rank) {
  const row = el("tr");
  row.dataset.id = invoice.invoice_id;

  cell(row, rank);

  const inv = cell(row, invoice.invoice_number);
  inv.appendChild(el("div", `${invoice.invoice_id} · ${invoice.po_number || "no PO"} · ${invoice.invoice_date}`, "small"));

  cell(row, invoice.vendor_name || invoice.vendor_id);
  cell(row, money.format(invoice.at_risk), "num risk");
  cell(row, money.format(invoice.amount), "num");
  // Track record instead of a raw score: how flags in this band turned out on past invoices
  const past = queue.track_record[invoice.band];
  const record = cell(row, "", "record");
  record.append(el("div", invoice.band, `band band-${invoice.band.replace(" ", "-").toLowerCase()}`));
  record.append(el("div", past && past.flags
    ? `${count.format(past.real)} of ${count.format(past.flags)} past flags were real problems (${Math.round(100 * past.real / past.flags)}%)`
    : "No past flags in this band yet", "small"));
  if (past && past.flags > 0 && past.flags < MIN_PAST_CASES) {
    // 7 of 7 looks like 100%, but on so few cases the true rate could be anywhere from about 60% to 100%
    record.append(el("div", `Too few past cases to judge (fewer than ${MIN_PAST_CASES})`, "few"));
  }

  // Model vs today's match rules: does the model add anything the free rules do not already catch?
  const compare = cell(row, "", "compare");
  compare.append(
    el("div", invoice.agreement, `tag tag-${invoice.agreement.replace(" ", "-").toLowerCase()}`),
    el("div", `Model: ${invoice.model_flag ? "flagged" : "passed"}`, "small"),
    el("div", `Rules: ${invoice.rules.length ? invoice.rules.join(", ") : "passed"}`, "small"),
  );

  const why = cell(row, "");
  if (invoice.duplicate) {
    // The duplicate rule's finding, kept apart from the model's reasons: the model never uses this check
    const dup = el("div", null, "dup");
    dup.append(el("span", "Duplicate check (rule, not the model): ", "dup-label"), el("span", invoice.duplicate));
    why.appendChild(dup);
  }
  if (invoice.reasons.length === 0) {
    why.textContent = "No single check stood out";
    why.className = "none";
  } else {
    const list = el("ol");
    for (const reason of invoice.reasons) list.appendChild(el("li", reason));
    why.appendChild(list);
  }
  why.appendChild(evidence(invoice));

  drawDecision(cell(row, "", "decision"), row, invoice);
  return row;
}

// The last column: the three actions, a reason picker, or the decision already made
function drawDecision(td, row, invoice, pending) {
  td.replaceChildren();
  const done = currentDecision(invoice.invoice_id);
  row.classList.toggle("decided", Boolean(done));

  if (done) {
    // Already decided: show it, with an Undo
    td.append(el("div", ACTIONS[done.decision].label, `status-${done.decision}`),
      el("div", done.reason, "small"),
      el("div", showTime(done.decided_at), "small"),
      button("Undo", "", () => decide(td, row, invoice, "undo")));
  } else if (pending) {
    // An action was chosen: the clerk must pick a reason before it is recorded
    const action = ACTIONS[pending];
    const pick = el("select");
    pick.append(el("option", `Reason to ${action.meaning}…`));
    pick.firstChild.value = "";
    for (const [code, text] of Object.entries(action.reasons)) {
      const option = el("option", text);
      option.value = code;
      pick.append(option);
    }
    const confirm = button(`Confirm: ${action.label}`, pending, () => decide(td, row, invoice, pending, pick.value));
    confirm.disabled = true;
    pick.addEventListener("change", () => { confirm.disabled = !pick.value; });
    td.append(pick, el("br"), confirm, button("Cancel", "", () => drawDecision(td, row, invoice)));
  } else {
    // Not decided yet: the three actions
    for (const [key, action] of Object.entries(ACTIONS)) {
      const b = button(action.label, key, () => drawDecision(td, row, invoice, key));
      b.title = action.meaning;
      td.append(b);
    }
  }
}

function button(label, className, onClick) {
  const b = el("button", label, className);
  b.type = "button";
  b.addEventListener("click", onClick);
  return b;
}

function decide(td, row, invoice, decision, reasonCode) {
  record(invoice, decision, reasonCode);
  showDownloadMessage("", false);            // the last export is now out of date
  drawDecision(td, row, invoice);
  drawSummary();
  updateGroupHeaders();
}

// ---------- Flat list or grouped by supplier ----------
// Each invoice row is built once and kept, so switching views never loses a half-made decision.
const rowsById = new Map();
const groupHeaders = [];               // [{header, invoices}] for the grouped view
const openSuppliers = new Set();       // suppliers whose invoices are showing

// A price hold or a quantity hold, from the figures on the row
const overPrice = (inv) => inv.po_unit_price !== null && inv.invoice_unit_price > inv.po_unit_price;
const shortNow = (inv) => inv.billed_to_date > inv.received_now;

function drawFlat(body) {
  queue.invoices.forEach((inv) => {
    const row = rowsById.get(inv.invoice_id);
    row.hidden = false;
    body.appendChild(row);
  });
}

function drawGrouped(body) {
  // Collect each supplier's invoices; they stay in queue order (most at risk first) inside the group
  const groups = new Map();
  for (const inv of queue.invoices) {
    if (!groups.has(inv.vendor_id)) groups.set(inv.vendor_id, []);
    groups.get(inv.vendor_id).push(inv);
  }
  const total = (list) => list.reduce((sum, inv) => sum + (inv.at_risk || 0), 0);
  // Suppliers with the most money at risk first; on a tie, by name so the order never changes
  const ordered = [...groups.values()].sort((a, b) =>
    total(b) - total(a) || (a[0].vendor_name || "").localeCompare(b[0].vendor_name || ""));

  groupHeaders.length = 0;
  for (const invoices of ordered) {
    const vendorId = invoices[0].vendor_id;
    const header = el("tr", null, "group");
    const td = el("td");
    td.colSpan = 9;
    header.appendChild(td);
    header.addEventListener("click", () => {
      if (openSuppliers.has(vendorId)) openSuppliers.delete(vendorId); else openSuppliers.add(vendorId);
      showGroup(header, invoices);
    });
    body.appendChild(header);
    groupHeaders.push({ header, invoices });
    for (const inv of invoices) body.appendChild(rowsById.get(inv.invoice_id));
    showGroup(header, invoices);
  }
}

// Open or close one supplier's invoices, and refresh its header line
function showGroup(header, invoices) {
  const open = openSuppliers.has(invoices[0].vendor_id);
  for (const inv of invoices) rowsById.get(inv.invoice_id).hidden = !open;
  drawGroupHeader(header, invoices, open);
}

function drawGroupHeader(header, invoices, open) {
  const atRisk = invoices.reduce((sum, inv) => sum + (inv.at_risk || 0), 0);
  const price = invoices.filter(overPrice).length;
  const short = invoices.filter(shortNow).length;
  const dups = invoices.filter((inv) => inv.duplicate).length;
  const toDecide = invoices.filter((inv) => !currentDecision(inv.invoice_id)).length;
  const td = header.firstChild;
  td.replaceChildren(
    el("span", open ? "▾" : "▸", "arrow"),
    el("span", invoices[0].vendor_name || invoices[0].vendor_id, "name"),
    el("span", `${money.format(atRisk)} at risk · ${invoices.length} flagged ` +
      `(${price} over PO price, ${short} still short of receipts) · ${toDecide} to decide`),
  );
  if (dups) td.append(el("span", ` · ${dups} possible duplicate${dups > 1 ? "s" : ""}`, "dup-label"));
  const disagree = invoices.filter((inv) => inv.agreement !== "Both").length;
  if (disagree) td.append(el("span", ` · ${disagree} where model and rules disagree`, "dup-label"));
}

function updateGroupHeaders() {
  for (const { header, invoices } of groupHeaders) {
    drawGroupHeader(header, invoices, openSuppliers.has(invoices[0].vendor_id));
  }
}

function drawList() {
  const body = document.querySelector("#queue tbody");
  body.replaceChildren();
  if (document.getElementById("group").checked) drawGrouped(body); else drawFlat(body);
}

// ---------- v10: today's tiles ----------
// Hours saved are MEASURED, not assumed: for each decision made today and still standing,
// saved = baseline minutes [Estimate] minus the minutes actually spent on it.
// Minutes spent = the gap since the clerk's previous action in this log, capped at the baseline,
// so a break never counts as work and no decision can save less than nothing.
// The first action of the day has no previous one to measure from, so it is counted as saving nothing.
const sameLocalDay = (iso, today) => new Date(iso).toDateString() === today.toDateString();

function todayCounts() {
  const today = new Date();
  const counts = { approve: 0, buyer: 0, reject: 0 };
  let savedMinutes = 0;
  const cap = queue.baseline_minutes;
  const todays = log.filter((e) => sameLocalDay(e.decided_at, today));   // log order = time order
  todays.forEach((entry, i) => {
    if (entry.decision === "undo") return;
    if (currentDecision(entry.invoice_id) !== entry) return;             // undone or replaced later: not counted
    counts[entry.decision] += 1;
    if (i === 0) return;                                                 // nothing to measure from
    const spent = (new Date(entry.decided_at) - new Date(todays[i - 1].decided_at)) / 60000;
    savedMinutes += cap - Math.min(spent, cap);
  });
  return { counts, savedHours: savedMinutes / 60 };
}

function tile(value, label, title) {
  const box = el("div", null, "tile");
  box.append(el("div", value, "value"));
  const lab = el("div", null, "label");
  lab.append(label);
  box.append(lab);
  if (title) box.title = title;
  return box;
}

function drawToday() {
  const { counts, savedHours } = todayCounts();
  const left = queue.invoices.filter((inv) => !currentDecision(inv.invoice_id)).length;
  const estimate = el("span");
  estimate.append("Est. hours saved today ", el("em", "[Estimate, practice timing]"));
  const box = document.getElementById("today");
  box.replaceChildren(
    tile(`${left.toLocaleString()} of ${queue.invoices.length.toLocaleString()}`, "In queue, left to decide"),
    tile(counts.approve.toLocaleString(), "Approved today"),
    tile(counts.buyer.toLocaleString(), "Sent to buyer today"),
    tile(counts.reject.toLocaleString(), "Rejected today"),
    tile(savedHours.toFixed(1), estimate,
      `For each decision today: ${queue.baseline_minutes} baseline minutes per exception [Estimate, config/baseline_cost.toml] ` +
      `minus the minutes actually spent, measured as the gap since the previous action, capped at ${queue.baseline_minutes}. ` +
      "The first action of the day counts as no saving. Fast practice clicks overstate it: not a business figure."),
  );
  box.hidden = false;
}

function drawSummary() {
  drawToday();
  const decided = queue.invoices.filter((inv) => currentDecision(inv.invoice_id)).length;
  const atRisk = queue.invoices.reduce((sum, inv) => sum + (inv.at_risk || 0), 0);
  const a = queue.agreement;
  document.getElementById("summary").textContent = (queue.test_name ? `${queue.test_name}. ` : "") +
    `${queue.flagged.toLocaleString()} of ${queue.invoices_scored.toLocaleString()} invoices flagged by ` +
    `${queue.model} (threshold ${queue.threshold}) or today's match rules, ${money.format(atRisk)} at risk. ` +
    `Both: ${a["Both"]}, model only: ${a["Model only"]}, rules only: ${a["Rules only"]}. ` +
    `Decided: ${decided.toLocaleString()}. Most money at risk first.`;
}

// ---------- Download the decision log as CSV ----------
function csvValue(value) {
  const text = value === undefined || value === null ? "" : String(value);
  return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;    // quote commas, quotes, line breaks
}

// v12: say what was exported, beside the button. Work still undecided gives a warning, not a refusal:
// refusing would leave finished decisions stuck in one browser.
// The box is made here, not in index.html, so an older page saved by the browser still works with this script.
const downloadMessage = el("p");
downloadMessage.id = "download-message";
downloadMessage.setAttribute("role", "status");       // read out by screen readers
document.querySelector("header").append(downloadMessage);

function showDownloadMessage(text, isWarning) {
  const box = downloadMessage;
  box.textContent = text;
  box.className = isWarning ? "warning" : "ok";
}

function downloadCsv() {
  if (log.length === 0) {
    showDownloadMessage("No decisions recorded yet, so no file was created.", true);
    return;
  }
  const byId = new Map(queue.invoices.map((inv) => [inv.invoice_id, inv]));
  const header = ["invoice_id", "invoice_number", "vendor_id", "vendor_name", "amount", "at_risk", "score",
                  "decision", "reason_code", "reason", "decided_at_utc", "decided_at_local", "time_zone",
                  "model", "threshold"];
  const lines = [header.join(",")];
  for (const entry of log) {
    const inv = byId.get(entry.invoice_id) || {};
    // Entries saved before local time was recorded get it worked out now, in this browser's zone
    const local = entry.decided_at_local || localIso(new Date(entry.decided_at));
    lines.push([entry.invoice_id, inv.invoice_number, inv.vendor_id, inv.vendor_name, inv.amount, inv.at_risk,
                inv.score, entry.decision, entry.reason_code, entry.reason, entry.decided_at, local,
                entry.time_zone || TIME_ZONE, entry.model, entry.threshold].map(csvValue).join(","));
  }
  const blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  const prefix = QUEUE_NAME === "main" ? "decisions" : `decisions-${QUEUE_NAME}`;   // test files are named apart
  link.download = `${prefix}-${localIso(new Date()).slice(0, 10)}.csv`;     // the clerk's date, not UTC's
  link.click();
  URL.revokeObjectURL(link.href);

  // The page cannot see whether the browser saved the file, so it says "sent", not "saved"
  const total = queue.invoices.length;
  const decided = queue.invoices.filter((inv) => currentDecision(inv.invoice_id)).length;
  const left = total - decided;
  showDownloadMessage(`${decided.toLocaleString()} of ${total.toLocaleString()} invoices decided. ` +
    (left ? `Warning: ${left.toLocaleString()} still undecided. ` : "") +
    `Sent to your browser as ${link.download}: check your downloads.`, left > 0);
}

// ---------- Start ----------
async function start() {
  document.getElementById("download").addEventListener("click", downloadCsv);
  try {
    const response = await fetch(QUEUES[QUEUE_NAME], { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    queue = await response.json();
  } catch (err) {
    const box = document.getElementById("error");
    box.hidden = false;
    box.textContent = `Could not load queue.json (${err.message}). Run app/score_queue.py, then serve the app ` +
      `folder with: .venv/Scripts/python.exe -m http.server 8000 --directory app`;
    document.getElementById("summary").textContent = "";
    return;
  }
  // Build every row once; the rank number is the invoice's place in the whole queue
  queue.invoices.forEach((invoice, i) => rowsById.set(invoice.invoice_id, drawRow(invoice, i + 1)));
  document.getElementById("group").addEventListener("change", drawList);
  drawList();
  document.getElementById("queue").hidden = false;
  drawSummary();
}

start();
