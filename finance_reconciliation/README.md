# AI Finance Controller — Bank ↔ Orders Reconciliation Agent

**Track:** AI Finance Controller (Razorpay AI Buildathon)

## The problem

Every merchant has two records of the same money: what the **bank** says came in,
and what the **internal system** says was ordered/invoiced. These rarely match
perfectly — delayed settlement, gateway fees, typo'd reference numbers, duplicate
entries, and outright failed payments all create drift. Today this reconciliation
is done by hand in spreadsheets. This agent automates it and — critically — is
honest about what it *can't* resolve.

## What it does

Given a batch of orders and a bank statement (86 orders / 90 bank transactions in
this run, synthetic but realistic), it:
1. Matches records with **increasing tolerance**, escalating from cheap/certain to
   expensive/fuzzy logic
2. Reports a **measured match rate**, not a demo-only success path
3. Produces a **classified exception list** — every unresolved record has a reason

## Architecture — 3-layer matching funnel

```
Orders CSV ─┐
            ├─> Layer 1: Exact match (amount + date + reference, all exact)
Bank CSV ───┘        │ unmatched
                      ▼
             Layer 2: Fuzzy match (amount tolerance ₹50, date tolerance 3 days,
                       reference similarity ≥70% via rapidfuzz)
                      │ still unmatched
                      ▼
             Layer 3: LLM judgment (Claude) — only called on the small shortlist
                       of plausible ambiguous pairs, decides match/no-match with
                       a stated reason. Skipped gracefully if no API key is set —
                       falls through to Layer 4 rather than guessing.
                      │ still unmatched
                      ▼
             Exception list — classified as: never paid, stray credit,
                       likely duplicate, or needs manual review
```

The LLM is used **only where deterministic logic genuinely can't decide** — not
as a first resort. This keeps it cheap, explainable, and auditable (every match
carries the layer + reason that resolved it).

## Results (this run)

| Metric | Value |
|---|---|
| Total orders | 86 |
| Match rate | 94.2% |
| Resolved by exact match (L1) | 60 |
| Resolved by fuzzy match (L2) | 21 |
| Unresolved orders (exceptions) | 5 — all genuinely unpaid/pending, correctly identified |
| Unresolved bank txns (exceptions) | 9 — mix of stray credits and duplicate entries, correctly flagged |

Full detail: `output/matched.csv`, `output/exceptions.csv`, `output/summary.md`

## How to run it

```bash
pip install pandas rapidfuzz anthropic --break-system-packages
python3 generate_data.py     # creates data/orders.csv and data/bank_statement.csv
python3 reconcile.py         # runs the 3-layer match, writes output/
```

To enable the Layer 3 LLM judgment step, set `ANTHROPIC_API_KEY` before running
`reconcile.py`. Without it, the pipeline still runs fully and correctly falls
back to reporting those pairs as exceptions rather than guessing.

## Why this design

- **Layered, not all-AI**: cheapest/most-certain checks run first; the LLM only
  sees the handful of genuinely ambiguous leftovers, keeping cost and latency low.
- **Auditable**: every match records which layer resolved it and why.
- **Honest**: exceptions are classified, not hidden. A 100% match rate on messy
  real-world data is a red flag, not a win — this reports 94.2% and shows exactly
  what's left over and why.

## Next steps for a fuller submission

- Swap synthetic CSVs for a live Razorpay test-mode settlement report + a mock
  orders table
- Add a small dashboard (upload → reconcile → live table view) — see build plan
- Add throughput timing for the "throughput + accuracy" bar the track asks for
