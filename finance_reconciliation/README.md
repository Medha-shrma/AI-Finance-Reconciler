# ReconAI — Cutting through the mismatch
### Bank ↔ Orders Reconciliation Dashboard & Agent

**Track:** AI Finance Controller (Razorpay AI Buildathon)
**App Name:** ReconAI
**Tagline:** "Cutting through the mismatch"

---

## The Problem

Every merchant has two records of the same money: what the **bank** says came in, and what the **internal system** says was ordered/invoiced. These rarely match perfectly — delayed settlement, gateway fees, typo'd reference numbers, duplicate entries, and outright failed payments all create drift. 

Today this reconciliation is done by hand in spreadsheets. **ReconAI** automates it through a multi-stage intelligent matching funnel and — critically — provides total transparency and honesty on what it *can't* resolve.

---

## 3-Layer Matching Funnel Architecture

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
                       a stated reason. Skipped gracefully if no API key is set.
                      │ still unmatched
                      ▼
             Exception list — classified as: never paid, stray credit,
                       likely duplicate, or needs manual review
```

---

## Key Features

1. **Dark Neon Fintech UI/UX**: High-fidelity dashboard inspired by modern financial interfaces with ambient mesh gradients, sleek stats cards, and glowing visual cues.
2. **Reconciliation Overview Stats**: Real-time display of **Total Orders**, **Match Rate %**, **Matched Records**, and **Exceptions**.
3. **Interactive Match Rate Donut Gauge**: Animated circular confidence gauge with layer-by-layer distribution bars.
4. **Dual Data Tables with Live Search & Tabs**:
   - **✨ Matched Records**: Color-coded emerald green rows with Resolution Layer badges (`L1 Exact`, `L2 Fuzzy`, `L3 LLM`) and match reason.
   - **⚠️ Exceptions & Anomalies**: Color-coded rose/amber rows with Side badges (`ORDER`, `BANK`), formatted currency (`₹`), and specific classification reason.
   - **📊 Split View**: Side-by-side view for quick audit comparisons.
5. **Real-Time Actions**:
   - **"Run Reconciliation"**: Triggers 3-layer matching and updates all dashboard cards and tables live without page reloads.
   - **"Regen Data"**: Re-generates synthetic datasets with realistic messy anomalies on the fly.
   - **Export Reports**: Instant one-click downloads for `matched.csv`, `exceptions.csv`, and `summary.md`.

---

## How to Run Locally

### 1. Install Dependencies
```bash
pip install flask pandas rapidfuzz
```

### 2. Launch the Web Dashboard
```bash
python app.py
```
Open your browser and navigate to: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

### 3. CLI Mode (Optional)
```bash
python generate_data.py   # creates data/orders.csv and data/bank_statement.csv
python reconcile.py       # runs the 3-layer match and writes output/
```
