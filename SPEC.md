# SPEC — Shipping Fee Calculator (Nool)

## What it does
Given a governorate, a parcel weight (kg) and an order total (EGP), return the
shipping fee in EGP. A command reads `orders.csv` and prints the fee (or an
error) for each order.

## Inputs and outputs
- Function: `shipping_fee(governorate: str, weight_kg: Decimal, order_total: Decimal) -> Decimal`
  - Returns the fee with 2 decimals (e.g. `60.00`).
  - Raises `ShippingError` with a code: `UNKNOWN_GOVERNORATE` or `INVALID_WEIGHT`.
- Command: `python shipping.py orders.csv`
  - CSV (UTF-8) columns: `order_id, customer_name, governorate, weight_kg, order_total`
  - Prints one line per order: `ORD-001: 60.00 EGP` or `ORD-005: ERROR UNKNOWN_GOVERNORATE`
    - A bad row prints an error line; the command carries on with the next row.
    - A weight or total that is not a number prints `ORD-xxx: ERROR INVALID_NUMBER`.

## Rules
1. Zone 1 = 50 EGP: Cairo, Giza
2. Zone 2 = 65 EGP: Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia, Beheira, Monufia
3. Zone 3 = 85 EGP: Aswan, Luxor, Qena, Sohag, Assiut, Minya, Red Sea, Matrouh
4. Names match ignoring upper/lower case and surrounding spaces.
   Any other name → `UNKNOWN_GOVERNORATE`.
5. Weight must be above 0, otherwise → `INVALID_WEIGHT`.
6. The base fee covers up to 2 kg (2.0 included). Each extra kg or part of a kg
   adds 10 EGP: extra = 10 × ceil(weight − 2).
7. If the order total is 1500.00 EGP or more, the fee is 0.00.
8. Errors are checked first: an invalid order is an error even if its total is ≥ 1500.00.
9. All money uses `Decimal`, never `float`.

## Edge cases
- Weight exactly 2.0 → no extra charge.
- Weight 2.01 → counts as one extra kg (+10).
- Order total exactly 1500.00 → free shipping.
- "  gIZa  " (odd spacing and case) → treated as Giza.
- Weight 0 or negative → error.
- "Damietta" is a real governorate but is not in any zone → error.

## Checks (input → expected output)
1. Giza, 2.01 kg, total 300.00 → 60.00 EGP
2. Cairo, 2.0 kg, total 300.00 → 50.00 EGP
3. Alexandria, 3.01 kg, total 500.00 → 85.00 EGP
4. Aswan, 1.5 kg, total 1500.00 → 0.00 EGP
5. Aswan, 1.5 kg, total 1499.99 → 85.00 EGP
6. "  gIZa  ", 1.0 kg, total 200.00 → 50.00 EGP
7. Damietta, 1.0 kg, total 200.00 → UNKNOWN_GOVERNORATE
8. Cairo, 0 kg, total 300.00 → INVALID_WEIGHT
9. Cairo, 0 kg, total 2000.00 → INVALID_WEIGHT
