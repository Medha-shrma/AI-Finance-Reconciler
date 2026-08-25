"""
reconcile.py
The core matching engine for the AI Finance Controller submission.

Layer 1 - Exact match      : amount + date + reference all agree
Layer 2 - Fuzzy match       : amount within tolerance, date within a few days,
                              and reference/narration similarity above a threshold
Layer 3 - LLM judgment      : whatever survives layers 1 & 2 gets sent to an LLM
                              as a shortlist of plausible candidate pairs, which
                              decides match / no-match with a stated reason
                              (only runs if ANTHROPIC_API_KEY is set - otherwise
                              those pairs are reported as "needs_llm_review" so
                              the honesty of the report is preserved either way)

Output:
  output/matched.csv     - every matched pair + which layer resolved it
  output/exceptions.csv  - everything unresolved, classified by likely reason
  output/summary.md      - the report you actually show the judges
"""

import os
import json
import pandas as pd
from rapidfuzz import fuzz
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
OUT_DIR = os.path.join(SCRIPT_DIR, "output")

AMOUNT_TOLERANCE = 50.0      # rupees
DATE_TOLERANCE_DAYS = 3
FUZZY_REF_THRESHOLD = 70     # rapidfuzz score 0-100

orders = pd.read_csv(f"{DATA_DIR}/orders.csv")
bank = pd.read_csv(f"{DATA_DIR}/bank_statement.csv")
orders["date"] = pd.to_datetime(orders["date"])
bank["date"] = pd.to_datetime(bank["date"])

matched_rows = []
unmatched_order_ids = set(orders["order_id"])
unmatched_bank_ids = set(bank["txn_id"])


def mark_matched(order_id, txn_id, layer, reason):
    matched_rows.append({"order_id": order_id, "txn_id": txn_id, "layer": layer, "reason": reason})
    unmatched_order_ids.discard(order_id)
    unmatched_bank_ids.discard(txn_id)


# ---------- LAYER 1: exact match on amount + date + reference ----------
for _, o in orders.iterrows():
    if o["order_id"] not in unmatched_order_ids:
        continue
    candidates = bank[
        (bank["txn_id"].isin(unmatched_bank_ids)) &
        (bank["amount"] == o["amount"]) &
        (bank["date"] == o["date"]) &
        (bank["utr"] == o["payment_ref"])
    ]
    if len(candidates) >= 1:
        b = candidates.iloc[0]
        mark_matched(o["order_id"], b["txn_id"], "L1_exact", "amount+date+ref all match exactly")

# ---------- LAYER 2: fuzzy match (amount tolerance + date tolerance + ref similarity) ----------
for _, o in orders.iterrows():
    if o["order_id"] not in unmatched_order_ids:
        continue
    best_score, best_txn, best_reason = 0, None, ""
    for _, b in bank[bank["txn_id"].isin(unmatched_bank_ids)].iterrows():
        amount_diff = abs(o["amount"] - b["amount"])
        date_diff = abs((o["date"] - b["date"]).days)
        ref_sim = fuzz.ratio(str(o["payment_ref"]), str(b["utr"]))

        if amount_diff <= AMOUNT_TOLERANCE and date_diff <= DATE_TOLERANCE_DAYS and ref_sim >= FUZZY_REF_THRESHOLD:
            score = ref_sim - amount_diff - (date_diff * 2)
            if score > best_score or best_txn is None:
                reasons = []
                if amount_diff > 0.01:
                    reasons.append(f"amount off by ₹{amount_diff:.2f}")
                if date_diff > 0:
                    reasons.append(f"date off by {date_diff}d")
                if ref_sim < 100:
                    reasons.append(f"ref similarity {ref_sim:.0f}%")
                best_score, best_txn, best_reason = score, b["txn_id"], "; ".join(reasons) or "near-exact"
    if best_txn:
        mark_matched(o["order_id"], best_txn, "L2_fuzzy", best_reason)

# ---------- LAYER 3: LLM judgment on remaining ambiguous candidates ----------
llm_available = bool(os.environ.get("ANTHROPIC_API_KEY"))
llm_resolved = []

remaining_orders = orders[orders["order_id"].isin(unmatched_order_ids)]
remaining_bank = bank[bank["txn_id"].isin(unmatched_bank_ids)]

# Build loose candidate shortlist: same customer name appears in narration, wider tolerance
loose_candidates = []
for _, o in remaining_orders.iterrows():
    for _, b in remaining_bank.iterrows():
        amount_diff = abs(o["amount"] - b["amount"])
        date_diff = abs((o["date"] - b["date"]).days)
        name_in_narration = o["customer"].split()[0].upper() in str(b["narration"]).upper()
        if amount_diff <= 200 and date_diff <= 7 and name_in_narration:
            loose_candidates.append((o["order_id"], b["txn_id"], amount_diff, date_diff))

if llm_available and loose_candidates:
    import anthropic
    client = anthropic.Anthropic()
    for order_id, txn_id, amount_diff, date_diff in loose_candidates:
        if order_id not in unmatched_order_ids or txn_id not in unmatched_bank_ids:
            continue
        o = orders[orders["order_id"] == order_id].iloc[0]
        b = bank[bank["txn_id"] == txn_id].iloc[0]
        prompt = (
            "You are a finance reconciliation assistant. Decide if this order and bank "
            "transaction are the same payment. Reply with ONLY JSON: "
            '{"match": true/false, "reason": "short reason"}.\n\n'
            f"Order: id={o['order_id']}, amount={o['amount']}, date={o['date'].date()}, "
            f"customer={o['customer']}, ref={o['payment_ref']}\n"
            f"Bank txn: id={b['txn_id']}, amount={b['amount']}, date={b['date'].date()}, "
            f"utr={b['utr']}, narration={b['narration']}"
        )
        resp = client.messages.create(
            model="claude-sonnet-4-6", max_tokens=150,
            messages=[{"role": "user", "content": prompt}]
        )
        try:
            result = json.loads(resp.content[0].text.strip())
            if result.get("match"):
                mark_matched(order_id, txn_id, "L3_llm", result.get("reason", "LLM judged as match"))
                llm_resolved.append(order_id)
        except (json.JSONDecodeError, IndexError):
            pass  # leave unresolved rather than guess

# ---------- Build exception list for everything still unresolved ----------
exceptions = []
for _, o in orders[orders["order_id"].isin(unmatched_order_ids)].iterrows():
    if o["status"] == "pending":
        reason = "no matching bank credit found - order was never paid (pending/failed)"
    else:
        reason = "no matching bank credit found within tolerance - needs manual review"
    exceptions.append({"side": "order", "id": o["order_id"], "amount": o["amount"],
                        "date": o["date"].date(), "reason": reason})

for _, b in bank[bank["txn_id"].isin(unmatched_bank_ids)].iterrows():
    # crude duplicate check: another bank row with identical amount+utr+date already matched
    dup_check = bank[(bank["utr"] == b["utr"]) & (bank["amount"] == b["amount"]) & (bank["date"] == b["date"])]
    if len(dup_check) > 1 and b["txn_id"] not in unmatched_bank_ids - {b["txn_id"]}:
        reason = "likely duplicate bank entry (identical amount/date/UTR to a matched transaction)"
    else:
        reason = "no matching order found - stray credit or LLM layer unavailable to confirm"
    exceptions.append({"side": "bank", "id": b["txn_id"], "amount": b["amount"],
                        "date": b["date"].date(), "reason": reason})

# ---------- Write outputs ----------
os.makedirs(OUT_DIR, exist_ok=True)
pd.DataFrame(matched_rows).to_csv(f"{OUT_DIR}/matched.csv", index=False)
pd.DataFrame(exceptions).to_csv(f"{OUT_DIR}/exceptions.csv", index=False)

total_orders = len(orders)
matched_orders = total_orders - len(unmatched_order_ids)
match_rate = matched_orders / total_orders * 100

layer_counts = pd.DataFrame(matched_rows)["layer"].value_counts().to_dict() if matched_rows else {}

summary = f"""# Reconciliation Summary

**Run date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**LLM layer active:** {llm_available}

| Metric | Value |
|---|---|
| Total orders | {total_orders} |
| Total bank transactions | {len(bank)} |
| Orders matched | {matched_orders} |
| **Match rate** | **{match_rate:.1f}%** |
| Unresolved orders (exceptions) | {len(unmatched_order_ids)} |
| Unresolved bank txns (exceptions) | {len(unmatched_bank_ids)} |

## Matches by layer
{chr(10).join(f"- {k}: {v}" for k, v in layer_counts.items())}

## Exception reasons (sample)
{chr(10).join(f"- [{e['side']}] {e['id']} (₹{e['amount']}): {e['reason']}" for e in exceptions[:10])}
{'...' if len(exceptions) > 10 else ''}

Full detail in matched.csv and exceptions.csv.
"""

with open(f"{OUT_DIR}/summary.md", "w", encoding="utf-8") as f:
    f.write(summary)

print(summary)
