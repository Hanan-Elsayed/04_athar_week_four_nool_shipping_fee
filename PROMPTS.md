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