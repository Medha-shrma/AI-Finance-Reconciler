# Reconciliation Summary

**Run date:** 2026-08-25 09:40
**Status:** 81 out of 86 orders matched automatically
**Breakdown:** 60 exact matches, 21 close matches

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
- [order] ORD1085 (Rs.6528.70): No matching bank payment found (order pending / failed)
- [order] ORD1084 (Rs.16137.09): No matching bank payment found (order pending / failed)
- [order] ORD1086 (Rs.23041.86): No matching bank payment found (order pending / failed)
- [order] ORD1082 (Rs.22683.58): No matching bank payment found (order pending / failed)
- [order] ORD1083 (Rs.4605.85): No matching bank payment found (order pending / failed)
- [bank] TXN5083 (Rs.19436.97): Bank payment with no matching order (stray credit)
- [bank] TXN5086 (Rs.17740.42): Bank payment with no matching order (stray credit)
- [bank] TXN5085 (Rs.14207.78): Bank payment with no matching order (stray credit)
- [bank] TXN5024 (Rs.11159.87): Likely duplicate bank entry (same amount & reference already matched)
- [bank] TXN5089 (Rs.10529.13): Likely duplicate bank entry (same amount & reference already matched)
...

Full detail in matched.csv and exceptions.csv.
