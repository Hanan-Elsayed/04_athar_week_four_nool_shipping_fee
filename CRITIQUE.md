# CRITIQUE — Copilot on the shipping fee calculator

## 1. What Copilot got right

1. **Rounds the extra weight up (`ROUND_CEILING`).**
   How I know: `python -m pytest` — checks 1–3 pass: Giza 2.01 kg → 60.00, Cairo 2.0 kg → 50.00, Alexandria 3.01 kg → 85.00.
2. **Correct free-shipping boundary and error order (`>=` 1500, errors checked before free shipping).**
   How I know: checks 4, 5 and 9 pass: total 1500.00 → 0.00, total 1499.99 → 85.00, weight 0 with total 2000.00 → INVALID_WEIGHT.

## 2. What Copilot got wrong

### Problem 1 — A tricky row that tests nothing

| Field | Details |
|---|---|
| Problem | The "weight exactly 2.0" row got a random total above 1500, so free shipping hides the weight rule |
| Code | `rows[0]["weight_kg"] = "2.00"` with a random `order_total` (commit 73ec40c) |
| Input that showed it | ORD-001: Cairo, 2.00 kg, total 1726.21 |
| Expected vs got | A row whose fee depends on the 2.0 kg rule (50.00) vs a row that is always 0.00 |
| How I found it | Opened orders.csv and worked out the expected fee for each tricky row by hand |
| Why it matters | If the weight code were wrong (e.g. +10 at exactly 2.0 kg), this row would still print 0.00 and the bug would be missed |

(more problems to come)

## 3. What I had to change

| # | Change | Why (problem no.) | How I checked it | Commit |
|---|---|---|---|---|
| 1 | Set ORD-001's order_total to 300.00 in make_data.py | 1 | Re-ran make_data.py: ORD-001 is now Cairo, 2.00, 300.00 (expected fee 50.00); other rows unchanged | 647bc63 |

## 4. Reflection

