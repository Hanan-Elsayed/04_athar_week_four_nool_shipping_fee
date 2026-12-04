# CRITIQUE — Copilot on the shipping fee calculator

Module: `shipping.py` (Nool shipping fee calculator). Built in 3 steps with Copilot: Plan → Agent (Interactive) → inline suggestions. Every prompt is in PROMPTS.md.

## 1. What Copilot got right

1. **`shipping_fee()` rounds the extra weight up and keeps money as `Decimal`.**
   Code: `(weight_kg - Decimal("2")).to_integral_value(rounding=ROUND_CEILING)` and `.quantize(Decimal("0.01"))` (commit 4079e54).
   How I know: `python -m pytest` right after step 1 → checks 1–3 pass: Giza 2.01 kg → 60.00, Cairo 2.0 kg → 50.00, Alexandria 3.01 kg → 85.00. The tests compare text (`"60.00"`), so a float (`60.0`) or a missing `.00` would have failed.
2. **The boundaries and the order of the checks are right.**
   Code: `if order_total >= Decimal("1500.00")`, placed after the governorate and weight checks (commit 4079e54).
   How I know: checks 4, 5 and 9 pass: total 1500.00 → 0.00, total 1499.99 → 85.00, weight 0 with total 2000.00 → INVALID_WEIGHT (an error, not free shipping).
3. **`make_data.py` is repeatable and writes UTF-8.**
   Code: `random.seed(42)` and `open("w", encoding="utf-8", newline="")` (commit 73ec40c).
   How I know: after my fix, re-running `python make_data.py` changed only the ORD-001 line of orders.csv (commit 647bc63: 1 line removed, 1 added). Running it again, then `git status`, shows "nothing to commit". The Arabic names display correctly in VS Code.

## 2. What Copilot got wrong

### Problem 1 — A tricky row that tests nothing (make_data.py)

| Field | Details |
|---|---|
| Problem | The "weight exactly 2.0" row got a random total above 1500, so free shipping hides the weight rule |
| Code | `rows[0]["weight_kg"] = "2.00"` with a random `order_total` (commit 73ec40c) |
| Input that showed it | ORD-001: Cairo, 2.00 kg, total 1726.21 |
| Expected vs got | A row whose fee depends on the 2.0 kg rule (50.00) vs a row that is always 0.00 |
| How I found it | Copilot said the CSV had "all six required edge cases". I opened orders.csv and worked out the expected fee of each tricky row by hand |
| Why it matters | If the weight code were wrong (e.g. +10 at exactly 2.0 kg), this row would still print 0.00 and the bug would be missed |

### Problem 2 — An accepted inline suggestion broke the whole module

| Field | Details |
|---|---|
| Problem | The `with` line had no `:`, so Python could not even load shipping.py |
| Code | `with open(path, newline="") as csvfile` (commit ec5912c) |
| Input that showed it | `python -m pytest` and `python shipping.py orders.csv` |
| Expected vs got | 10 passed (as after step 1) vs `SyntaxError: expected ':'` and "collected 0 items / 1 error" |
| How I found it | Red squiggle in the editor, then the test run |
| Why it matters | One missing character in step 2 broke the 10 checks that already passed in step 1. Every accepted suggestion needs a test run |

### Problem 3 — Looks right, crashes on Windows: no encoding

| Field | Details |
|---|---|
| Problem | The CSV is opened without `encoding="utf-8"`. Python 3.13 on Windows then reads it as cp1252, which cannot decode Arabic |
| Code | `with open(path, newline="") as csvfile` (commit ec5912c) |
| Input that showed it | `python shipping.py orders.csv` with Python 3.13.0 on Windows; ORD-010 has the Arabic name فاطمة حسن |
| Expected vs got | 30 fee lines vs `UnicodeDecodeError: 'charmap' codec can't decode byte 0x81 in position 424` and 0 lines (test: `assert 0 == 30`) |
| How I found it | `test_command_on_orders_csv` failed, then I ran the command myself and read the traceback |
| Why it matters | The line looks normal and works on Linux/macOS and on Python 3.15 (UTF-8 by default), so it passes a quick review. On a Nool colleague's Windows machine with an older Python, it crashes before printing a single fee. Our rules file says to use UTF-8, but VS Code does not apply instruction files to inline suggestions ([docs](https://code.visualstudio.com/docs/copilot/customization/custom-instructions)) |

### Problem 4 — Right numbers, wrong output format

| Field | Details |
|---|---|
| Problem | The command printed only the fee or the error code, not the line format in SPEC.md |
| Code | `print(fee)` and `print(e.code)` (commit ec5912c) |
| Input that showed it | `python shipping.py orders.csv` |
| Expected vs got | `ORD-001: 50.00 EGP` / `ORD-005: ERROR UNKNOWN_GOVERNORATE` vs `50.00` / `UNKNOWN_GOVERNORATE` |
| How I found it | `test_command_on_orders_csv` failed on `"ORD-001: 50.00 EGP" in lines` |
| Why it matters | Nobody can tell which order a fee belongs to. If one row is removed, every fee after it lines up with the wrong order |

### Problem 5 — One bad number stops the whole run

| Field | Details |
|---|---|
| Problem | Only `ShippingError` is caught. `Decimal("abc")` raises `decimal.InvalidOperation`, which ends the program |
| Code | `except ShippingError as e:` with no other handler (commit ec5912c) |
| Input that showed it | bad.csv: ORD-901 with weight `abc`, then ORD-902 (Giza, 1.0 kg, 300.00) |
| Expected vs got | `ORD-901: ERROR INVALID_NUMBER` then `ORD-902: 50.00 EGP` vs a traceback and nothing for ORD-902 |
| How I found it | SPEC.md says a bad row prints an error line and the command carries on. orders.csv has no bad numbers, so the tests could not see this; I made bad.csv to try it |
| Why it matters | In a file of 500 orders, one typo in row 3 means no fee for the 497 orders after it |

## 3. What I had to change

| # | Change | Why (problem no.) | How I checked it | Commit |
|---|---|---|---|---|
| 1 | Set ORD-001's order_total to 300.00 in make_data.py | 1 | Re-ran make_data.py: ORD-001 is now Cairo, 2.00, 300.00 (expected 50.00); no other row changed | 647bc63 |
| 2 | Added the missing `:` | 2 | `python -m pytest`: back to 10 passed (only the CSV test still failing) | 92c40ff |
| 3 | `open(path, encoding="utf-8", newline="")` | 3 | `python shipping.py orders.csv` prints 30 lines, no crash | 0fa205a |
| 4 | Print `ORD-xxx: <fee> EGP` and `ORD-xxx: ERROR <code>` | 4 | `python -m pytest`: 11 passed | 341755c |
| 5 | Import `InvalidOperation`; catch it and print `ORD-xxx: ERROR INVALID_NUMBER` | 5 | `python shipping.py bad.csv` prints the error for ORD-901 and `ORD-902: 50.00 EGP`; `python -m pytest`: 11 passed | b192720 |

Other things I did myself (not fixes to Copilot's code):
- Typed `sys.exit(main(sys.argv[1]))` because no inline suggestion appeared after `if __name__ == "__main__":`.
- Added `.gitignore` for `__pycache__/` and `.pytest_cache/` (commit 66a383f).

### Changes to SPEC.md or tests after I started building
- **SPEC.md:** added "A weight or total that is not a number prints `ORD-xxx: ERROR INVALID_NUMBER`." SPEC.md already said a bad row prints an error line, but it did not name the error, and Fix 5 needed one. This went in commit b0d8b59. The message of b192720 says "SPEC updated", but SPEC.md was missed in that commit.
- **Tests:** no changes after building started.

## 4. Reflection

- I would trust Copilot again for a small, pure calculation with a clear spec and tests written first: `shipping_fee()` passed all 10 checks on the first try.
- I would not trust inline suggestions for file reading and output without a test run: they don't see the rules file, and in a few accepted lines they dropped the encoding, the output format and the error handling.
- I would not trust a summary like "all six edge cases included": a row can be present and still test nothing.
- One line I would add to SPEC.md: "Open orders.csv with `encoding="utf-8"`; Windows Python before 3.15 does not use UTF-8 by default."