# ReconAI 🔴
Cutting through the mismatch.

**Built for Razorpay's AI Buildathon — AI Finance Controller track**

## The Problem

Every business keeps two records of the same money:

- What the **bank** says came in
- What the **internal system** says was ordered or invoiced

These two lists almost never match perfectly. Payments settle a day late, gateway fees shave a few rupees off, reference numbers get typo'd, some orders never get paid at all, and banks occasionally log the same credit twice.

Today, someone reconciles these by hand in a spreadsheet — slow, error-prone, and impossible to scale. **ReconAI automates this**, and unlike a typical demo, it doesn't hide its failures. It tells you exactly which records it couldn't resolve, and why.

## What ReconAI Does

Given a batch of orders and a bank statement, ReconAI:

1. Matches records automatically, escalating from cheap/certain checks to more advanced ones
2. Reports a **measured match rate** — not a cherry-picked success path
3. Produces a **classified exception list** — every unresolved record comes with a reason

## How It Works — The 3-Layer Matching Funnel

```
Orders ─┐
        ├──▶ Layer 1 — Exact Match
Bank ───┘     amount + date + reference all match exactly
                        │ still unmatched
                        ▼
              Layer 2 — Fuzzy Match
              amount within ₹50, date within 3 days,
              reference similarity ≥ 70% (via rapidfuzz)
                        │ still unmatched
                        ▼
              Layer 3 — AI Judgment (Claude)
              only the small shortlist of genuinely ambiguous
              pairs get sent to an LLM to decide match / no-match,
              with a stated reason
                        │ still unmatched
                        ▼
              Exceptions — classified as: never paid,
              stray credit, likely duplicate, or needs review
```

The AI layer is used **only where deterministic logic can't decide** — not as a first resort. This keeps it fast, cheap, and auditable: every match is tagged with the layer and reason that resolved it.

## Results (sample run — 86 orders / 90 bank transactions)

| Metric | Value |
|---|---|
| Match rate | **94.2%** |
| Resolved by exact match | 60 |
| Resolved by fuzzy match | 21 |
| Genuine exceptions | 14 (5 unpaid orders, 9 unmatched/duplicate bank entries — all correctly classified) |

## Dashboard

A simple web dashboard sits on top of the matching engine:

- **Run Reconciliation** — one click, runs the full pipeline
- **Live summary** — match rate, matched count, exception count, updated instantly
- **Two tables** — matched records (green) and exceptions (amber/red), each with a plain-English reason

## Tech Stack

| Layer | Tool |
|---|---|
| Matching logic | Python, pandas |
| Fuzzy text matching | rapidfuzz |
| AI judgment layer | Claude (Anthropic API) |
| Backend | Flask |
| Frontend | HTML / CSS / JS |
| Data | Synthetic CSVs, deliberately messy to mirror real-world drift |

## Project Structure

```
finance_reconciliation/
├── app.py                  ← Flask backend / dashboard server
├── generate_data.py        ← creates synthetic orders + bank data
├── reconcile.py             ← the 3-layer matching engine
├── templates/
│   └── index.html           ← dashboard UI
├── static/
│   ├── app.js
│   └── style.css
├── data/
│   ├── orders.csv
│   └── bank_statement.csv
└── output/
    ├── matched.csv
    ├── exceptions.csv
    └── summary.md
```

## Running It Locally

```bash
pip install pandas rapidfuzz flask anthropic
python generate_data.py           # creates the synthetic dataset
python app.py                     # starts the dashboard
```

Then open the local link printed in the terminal (usually `http://127.0.0.1:5000`) and click **Run Reconciliation**.

To enable the Layer 3 AI judgment step, set an `ANTHROPIC_API_KEY` environment variable before running. Without it, the pipeline still runs fully and correctly falls back to reporting ambiguous pairs as exceptions rather than guessing.

## Why This Design

- **Layered, not all-AI** — the cheapest, most certain checks run first; AI only sees the handful of genuinely ambiguous leftovers, keeping cost and latency low
- **Auditable** — every match records which layer resolved it and why
- **Honest** — a 100% match rate on messy real-world data would be a red flag, not a win. ReconAI reports 94.2% and shows exactly what's left over and why

## Built For

**Razorpay AI Buildathon 2026 — AI Finance Controller track**

The track asks for an agent that closes one finance-ops loop across a 50+ record batch, reporting throughput, measured accuracy, and an honest exception list. ReconAI does exactly that, wrapped in a dashboard built for a live demo.

## Next Steps

- Swap synthetic data for a live Razorpay test-mode settlement report
- Add throughput/timing metrics alongside accuracy
- Expand the exception classifier with more nuanced reason codes
