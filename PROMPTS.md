# Prompts log

## 1 — Generate make_data.py
- **Mode:** Agent (Interactive)
- **Model:** Copilot Fusion
- **Prompt:**
  > Create make_data.py that writes orders.csv for the shipping fee calculator in SPEC.md.
- Columns: order_id, customer_name, governorate, weight_kg, order_total
- 30 rows of made-up data; customer names mixed Arabic and English
- Use random.seed(42) so every run gives the same file
- Save the CSV as UTF-8
- Standard library only
- Include these tricky rows on purpose: weight exactly 2.0; weight 2.01;
  order_total exactly 1500.00; governorate "  gIZa  " with odd spacing and case;
  an unknown governorate "Damietta"; weight 0
- **Result:** Edited — script ran and was deterministic, but ORD-001 (weight 2.0) got total 1726.21, so free shipping hid the weight rule. I set its total to 300.00 by hand.

## 2 — Plan the module
- **Mode:** Plan
- **Model:** - **Model:** Copilot Fusion (auto-selected GPT-6 Luna)
- **Prompt:**
  > Read SPEC.md, .github/copilot-instructions.md and tests/test_shipping.py. Propose a short plan for shipping.py, built in 2 small steps: (1) ShippingError and the shipping_fee() function, (2) the command that reads orders.csv and prints one line per order. Keep the module under 150 lines. Do not write or change any files yet.
- **Result:** Accepted — 2-step plan: shipping_fee() with Decimal and validation before free shipping, then the UTF-8 CSV command. No repo files changed.

## 3 — Build step 1: shipping_fee()
- **Mode:** Agent (Interactive)
- **Model:** Copilot Fusion (write the model it says it selected)
- **Prompt:**
  > Implement step 1 of the plan only: create shipping.py with ShippingError and shipping_fee(governorate, weight_kg, order_total) as described in SPEC.md. Do not add the CSV command yet. Do not change SPEC.md, the tests or any other file. Then run: python -m pytest
- **Result:** Accepted — 47 lines, Decimal + ROUND_CEILING. pytest: 10 passed, 1 failed (CSV command test, expected: not built yet). Read the whole file; no changes needed.


## 4 — Build step 2: CSV command
- **Mode:** Inline suggestions
- **Model:** gpt-41-copilot (inline completions model, seen in the Copilot Chat output log)
- **Prompt (what I typed before accepting suggestions):**
  > The docstring `"""Read the orders CSV at path and print one line per order, as in SPEC.md."""`, the comment `# read each row with csv.DictReader and print the fee for each order`, then `with`. Copilot completed the with/for/try block. No suggestion appeared after `if __name__ == "__main__":`, so I typed `sys.exit(main(sys.argv[1]))` myself.
- **Result:** Edited — accepted the with/for/try block, then fixed 4 problems: missing `:` (SyntaxError), no `encoding` (UnicodeDecodeError on Arabic names with Python 3.13 on Windows), wrong output format, and a bad number crashing the whole run.