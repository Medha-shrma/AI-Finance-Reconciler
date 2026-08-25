# Reconciliation Summary

**Run date:** 2026-08-25 08:14
**LLM layer active:** False

| Metric | Value |
|---|---|
| Total orders | 86 |
| Total bank transactions | 90 |
| Orders matched | 81 |
| **Match rate** | **94.2%** |
| Unresolved orders (exceptions) | 5 |
| Unresolved bank txns (exceptions) | 9 |

## Matches by layer
- L1_exact: 60
- L2_fuzzy: 21

## Exception reasons (sample)
- [order] ORD1083 (₹17718.13): no matching bank credit found - order was never paid (pending/failed)
- [order] ORD1082 (₹9616.09): no matching bank credit found - order was never paid (pending/failed)
- [order] ORD1086 (₹6097.83): no matching bank credit found - order was never paid (pending/failed)
- [order] ORD1085 (₹8661.46): no matching bank credit found - order was never paid (pending/failed)
- [order] ORD1084 (₹21891.5): no matching bank credit found - order was never paid (pending/failed)
- [bank] TXN5082 (₹1434.98): no matching order found - stray credit or LLM layer unavailable to confirm
- [bank] TXN5085 (₹24694.0): no matching order found - stray credit or LLM layer unavailable to confirm
- [bank] TXN5089 (₹2578.77): likely duplicate bank entry (identical amount/date/UTR to a matched transaction)
- [bank] TXN5083 (₹19874.23): no matching order found - stray credit or LLM layer unavailable to confirm
- [bank] TXN5039 (₹11032.72): likely duplicate bank entry (identical amount/date/UTR to a matched transaction)
...

Full detail in matched.csv and exceptions.csv.
