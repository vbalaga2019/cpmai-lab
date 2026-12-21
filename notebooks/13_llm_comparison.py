"""
Phase IV: can an LLM triage invoices from a plain-English prompt? (synthetic data)

Claude reads 100 invoices from the new batch, one at a time, under two prompts:
    A  no policy:   "should AP hold or pay this invoice?"
    B  with policy: the same, plus AP's three match rules in plain English
The match rules and classifier v0.1 are scored on the same 100.

Claude runs through the Claude Code command line, in an empty folder with all tools switched off,
so it cannot open the answer key. Usage counts toward the Claude plan of whoever runs this.
Answers are saved as they arrive, so a stopped run picks up where it left off.
    python notebooks/13_llm_comparison.py --trial   (3 ORIGINAL invoices, to check the setup)
    python notebooks/13_llm_comparison.py
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import importlib
import json
import subprocess
import sys
import tempfile
import time

import joblib
import pandas as pd

# ---------- Choices fixed before the run ----------
SEED = 42
MODEL = "claude-opus-5-5"
SAMPLE = {"price_variance": 20, "quantity_short": 20, "duplicate": 10, "clean": 50}
AT_ONCE = 5                  # how many invoices to send in parallel

PROMPT_A = """You are an accounts payable clerk. Decide whether to HOLD this supplier invoice for review or PAY it.
Use only the facts given. Reply with one line of JSON and nothing else:
{"decision": "HOLD" or "PAY", "reason": "at most 15 words"}"""

PROMPT_B = PROMPT_A + """

Company policy. HOLD the invoice if any of these is true, otherwise PAY it:
1. Price: the invoice unit price differs from the PO unit price by more than 2%.
2. Quantity: total units billed on the PO, including this invoice, are more than total units received so far.
3. Duplicate: it looks like a bill we already have. Either the invoice number has the same digits as an earlier
   one (INV-01042 and 1042 match), or the amount repeats and the PO is now billed for more than was ordered.
Part-deliveries billed in several invoices are normal, even when the amounts are equal."""

PROMPTS = {"A no policy": PROMPT_A, "B with policy": PROMPT_B}

ROOT = Path(__file__).resolve().parent.parent
TRIAL = "--trial" in sys.argv
BATCH = ROOT / "data" if TRIAL else ROOT / "data" / "new_batch"
OUT = ROOT / "data" / "new_batch" / "llm_answers.csv"


def load_facts():
    """Read the raw files. The answer key is used only to choose the sample and to score."""
    invoices = pd.read_csv(BATCH / "invoices.csv", dtype={"invoice_number": str}).merge(
        pd.read_csv(BATCH / "purchase_orders.csv").drop(columns="vendor_id"), on="po_number")
    receipts = pd.concat([pd.read_csv(BATCH / f) for f in ["goods_receipts.csv", "late_receipts.csv"]])
    return invoices, receipts, pd.read_csv(BATCH / "answer_key.csv")


def describe(invoice, invoices, receipts):
    """Write one invoice as plain facts, using only what AP knew on the invoice date."""
    po = invoice["po_number"]
    earlier = invoices[(invoices["po_number"] == po) & (invoices["invoice_id"] < invoice["invoice_id"])]
    seen = receipts[(receipts["po_number"] == po) & (receipts["receipt_date"] <= invoice["invoice_date"])]
    lines = [
        f"Invoice {invoice['invoice_number']}, dated {invoice['invoice_date']}: "
        f"{invoice['invoice_quantity']} units at ${invoice['invoice_unit_price']:.2f}, "
        f"total ${invoice['invoice_amount']:.2f}",
        f"Purchase order {po}, dated {invoice['po_date']}: "
        f"{invoice['po_quantity']} units at ${invoice['po_unit_price']:.2f}",
        f"Goods received on this PO by the invoice date: {int(seen['received_quantity'].sum())} units",
        "Earlier invoices on this PO:" + ("" if len(earlier) else " none"),
    ]
    lines += [f"  - {e.invoice_number}, dated {e.invoice_date}: {e.invoice_quantity} units, ${e.invoice_amount:.2f}"
              for e in earlier.itertuples()]
    return "\n".join(lines)


def ask(job, folder):
    """Send one invoice to Claude and return its decision, time and cost."""
    invoice_id, prompt_name, facts = job
    command = ["claude", "-p", "--model", MODEL, "--system-prompt", PROMPTS[prompt_name], "--tools", "",
               "--safe-mode", "--strict-mcp-config", "--no-session-persistence", "--output-format", "json"]
    started = time.time()
    run = subprocess.run(command, input=facts, capture_output=True, text=True, encoding="utf-8", cwd=folder)
    row = {"invoice_id": invoice_id, "prompt": prompt_name, "seconds": round(time.time() - started, 1)}
    try:
        reply = json.loads(run.stdout)
        text = reply["result"]
        answer = json.loads(text[text.index("{"): text.rindex("}") + 1])
        assert answer["decision"] in ("HOLD", "PAY")
        usage = reply["usage"]
        read = sum(usage.get(k, 0) for k in
                   ["input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"])
        row.update(decision=answer["decision"], reason=answer["reason"], list_price_usd=reply["total_cost_usd"],
                   tokens_in=read, tokens_out=usage["output_tokens"], models=" ".join(reply.get("modelUsage", {})))
    except (ValueError, KeyError, AssertionError) as problem:
        # Never guess a decision: record the failure and report it
        row.update(decision="FAILED", reason=f"{problem!r} {run.stdout[:200]} {run.stderr[:200]}")
    return row


def run_jobs(jobs, save_to=None):
    """Send the jobs a few at a time, saving each answer as it arrives."""
    rows = []
    with tempfile.TemporaryDirectory() as empty, ThreadPoolExecutor(AT_ONCE) as pool:
        for row in pool.map(lambda job: ask(job, empty), jobs):
            rows.append(row)
            if save_to:
                old = pd.read_csv(save_to) if save_to.exists() else pd.DataFrame()
                pd.concat([old, pd.DataFrame([row])]).to_csv(save_to, index=False)
    return pd.DataFrame(rows)


def main():
    invoices, receipts, answers = load_facts()
    by_id = invoices.set_index("invoice_id", drop=False)

    if TRIAL:
        picked = answers.groupby("true_cause").sample(1, random_state=SEED)["invoice_id"].head(3)
        jobs = [(i, p, describe(by_id.loc[i], invoices, receipts)) for i in picked for p in PROMPTS]
        print(jobs[0][2], "\n")
        print(run_jobs(jobs).merge(answers, on="invoice_id").to_string())
        return

    sample = pd.concat([answers[answers["true_cause"] == cause].sample(n, random_state=SEED)
                        for cause, n in SAMPLE.items()]).sample(frac=1, random_state=SEED)   # mixed order
    done = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["invoice_id", "prompt", "decision"])
    done = done[done["decision"] != "FAILED"]          # failed calls are tried again
    if OUT.exists():
        done.to_csv(OUT, index=False)
    finished = set(zip(done["invoice_id"], done["prompt"]))
    jobs = [(i, p, describe(by_id.loc[i], invoices, receipts))
            for i in sample["invoice_id"] for p in PROMPTS if (i, p) not in finished]
    print(f"{len(jobs)} invoices to send, {len(finished)} already answered")
    if jobs and "--saved-only" in sys.argv:            # a rebuild must never call Claude: it costs money and may differ
        sys.exit("STOP: some saved answers are missing. Run without --saved-only to ask Claude again")
    if jobs:
        run_jobs(jobs, OUT)

    # ---------- Score everyone on the same 100 ----------
    llm = pd.read_csv(OUT)
    failed = (llm["decision"] == "FAILED").sum()
    assert failed == 0, f"{failed} calls failed. Run again to retry them"
    table = sample.merge(pd.read_csv(BATCH / "prepared.csv"), on="invoice_id").set_index("invoice_id")
    classifier = importlib.import_module("12_classifier")
    model = joblib.load(ROOT / "models" / "classifier_v0.1.joblib")
    flags = {"Match rules": classifier.match_rules(table),
             "Classifier v0.1": pd.Series(model.predict(table[classifier.FEATURES]) == 1, index=table.index)}
    for name in PROMPTS:
        flags[f"Claude, {name}"] = (llm[llm["prompt"] == name].set_index("invoice_id")["decision"]
                                    .reindex(table.index) == "HOLD")
    real = table["true_cause"] != "clean"
    print(f"\nSame {len(table)} invoices: {real.sum()} exceptions, {(~real).sum()} clean")
    for name, flagged in flags.items():
        by_cause = flagged.groupby(table["true_cause"]).sum().drop("clean").to_dict()
        print(f"   {name:<24} caught {(flagged & real).sum()} of {real.sum()}, wrongly held "
              f"{(flagged & ~real).sum()} of {(~real).sum()}   {by_cause}")

    print("\nTime and cost per invoice (cost at API list price):")
    print(llm.groupby("prompt")[["seconds", "list_price_usd", "tokens_in", "tokens_out"]].mean().round(4).to_string())
    print(f"Models that answered: {', '.join(llm['models'].unique())}")

    print("\nClaude's mistakes:")
    llm = llm.merge(answers, on="invoice_id")
    wrong = llm[(llm["decision"] == "HOLD") != (llm["true_cause"] != "clean")]
    print(wrong.sort_values(["prompt", "true_cause"])[["prompt", "invoice_id", "true_cause", "decision", "reason"]]
          .to_string(index=False) if len(wrong) else "none")


if __name__ == "__main__":
    main()
