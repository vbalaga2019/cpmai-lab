// AP review queue (practice app, synthetic data).
// Loads queue.json, lists flagged invoices highest risk first, and records each decision in this browser.
//
// Decisions are kept as a log that is only ever added to: an Undo adds an "undo" row rather than
// erasing the earlier decision. That keeps a full audit trail, as the human-in-the-loop design asks.

const STORAGE_KEY = "cpmai-ap-decisions-v1";
let queue = null;            // the contents of queue.json
let log = loadLog();         // [{invoice_id, decision, decided_at, model, threshold}, ...]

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

function record(invoice, decision) {
  log.push({
    invoice_id: invoice.invoice_id,
    decision: decision,                       // "approve", "reject" or "undo"
    decided_at: new Date().toISOString(),     // UTC time, for example 2026-12-17T14:03:22.104Z
    model: queue.model,
    threshold: queue.threshold,
  });
  saveLog();
}

// ---------- Drawing the page ----------
const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function cell(row, text, className) {
  const td = document.createElement("td");
  td.textContent = text;                      // textContent, never innerHTML: data is shown, not run
  if (className) td.className = className;
  row.appendChild(td);
  return td;
}

function drawRow(invoice, rank) {
  const row = document.createElement("tr");
  row.dataset.id = invoice.invoice_id;

  cell(row, rank);

  const inv = cell(row, invoice.invoice_number);
  const detail = document.createElement("div");
  detail.className = "small";
  detail.textContent = `${invoice.invoice_id} · ${invoice.po_number || "no PO"} · ${invoice.invoice_date}`;
  inv.appendChild(detail);

  cell(row, invoice.vendor_name || invoice.vendor_id);
  cell(row, money.format(invoice.amount), "num");
  cell(row, invoice.score.toFixed(3), "num");

  const why = cell(row, "");
  if (invoice.reasons.length === 0) {
    why.textContent = "No single check stood out";
    why.className = "none";
  } else {
    const list = document.createElement("ol");
    for (const reason of invoice.reasons) {
      const li = document.createElement("li");
      li.textContent = reason;
      list.appendChild(li);
    }
    why.appendChild(list);
    if (invoice.reasons.length === 1) {
      const only = document.createElement("div");
      only.className = "small";
      only.textContent = "Only one check drove this flag";
      why.appendChild(only);
    }
  }

  drawDecision(cell(row, ""), row, invoice);
  return row;
}

// The last column: two buttons, or the decision already made with an Undo button
function drawDecision(td, row, invoice) {
  td.replaceChildren();
  const done = currentDecision(invoice.invoice_id);
  row.classList.toggle("decided", Boolean(done));

  if (done) {
    const status = document.createElement("div");
    status.className = done.decision === "approve" ? "status-approve" : "status-reject";
    status.textContent = done.decision === "approve" ? "Approved" : "Rejected";
    const when = document.createElement("div");
    when.className = "small";
    when.textContent = new Date(done.decided_at).toLocaleString();
    td.append(status, when, button("Undo", "", () => decide(td, row, invoice, "undo")));
  } else {
    td.append(
      button("Approve", "approve", () => decide(td, row, invoice, "approve")),
      button("Reject", "reject", () => decide(td, row, invoice, "reject")),
    );
  }
}

function button(label, className, onClick) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = label;
  if (className) b.className = className;
  b.addEventListener("click", onClick);
  return b;
}

function decide(td, row, invoice, decision) {
  record(invoice, decision);
  drawDecision(td, row, invoice);
  drawSummary();
}

function drawSummary() {
  const decided = queue.invoices.filter((inv) => currentDecision(inv.invoice_id)).length;
  document.getElementById("summary").textContent =
    `${queue.flagged.toLocaleString()} of ${queue.invoices_scored.toLocaleString()} invoices flagged by ` +
    `${queue.model} at threshold ${queue.threshold}. Decided: ${decided.toLocaleString()}. ` +
    `Highest score first; equal scores show the larger amount first.`;
}

// ---------- Download the decision log as CSV ----------
function csvValue(value) {
  const text = value === undefined || value === null ? "" : String(value);
  return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;    // quote commas, quotes, line breaks
}

function downloadCsv() {
  const byId = new Map(queue.invoices.map((inv) => [inv.invoice_id, inv]));
  const header = ["invoice_id", "invoice_number", "vendor_id", "vendor_name", "amount", "score",
                  "decision", "decided_at", "model", "threshold"];
  const lines = [header.join(",")];
  for (const entry of log) {
    const inv = byId.get(entry.invoice_id) || {};
    lines.push([entry.invoice_id, inv.invoice_number, inv.vendor_id, inv.vendor_name, inv.amount, inv.score,
                entry.decision, entry.decided_at, entry.model, entry.threshold].map(csvValue).join(","));
  }
  const blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `decisions-${new Date().toISOString().slice(0, 10)}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}

// ---------- Start ----------
async function start() {
  document.getElementById("download").addEventListener("click", downloadCsv);
  try {
    const response = await fetch("queue.json", { cache: "no-store" });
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
  const body = document.querySelector("#queue tbody");
  queue.invoices.forEach((invoice, i) => body.appendChild(drawRow(invoice, i + 1)));
  document.getElementById("queue").hidden = false;
  drawSummary();
}

start();
