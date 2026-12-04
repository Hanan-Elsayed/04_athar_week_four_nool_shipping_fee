import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from shipping import ShippingError, shipping_fee

PROJECT = Path(__file__).resolve().parent.parent


# Checks 1-6 from SPEC.md: valid orders -> fee with 2 decimals
@pytest.mark.parametrize(
    "governorate, weight, total, expected",
    [
        ("Giza", "2.01", "300.00", "60.00"),        # check 1: 0.01 kg extra -> +10
        ("Cairo", "2.0", "300.00", "50.00"),        # check 2: exactly 2 kg -> no extra
        ("Alexandria", "3.01", "500.00", "85.00"),  # check 3: 1.01 kg extra -> +20
        ("Aswan", "1.5", "1500.00", "0.00"),        # check 4: exactly 1500 -> free
        ("Aswan", "1.5", "1499.99", "85.00"),       # check 5: just below 1500
        ("  gIZa  ", "1.0", "200.00", "50.00"),     # check 6: odd spacing and case
    ],
)
def test_fee(governorate, weight, total, expected):
    fee = shipping_fee(governorate, Decimal(weight), Decimal(total))
    assert str(fee) == expected  # also catches float (60.0) or missing decimals (60)


# Checks 7-9 from SPEC.md + negative weight edge case: errors
@pytest.mark.parametrize(
    "governorate, weight, total, code",
    [
        ("Damietta", "1.0", "200.00", "UNKNOWN_GOVERNORATE"),  # check 7
        ("Cairo", "0", "300.00", "INVALID_WEIGHT"),            # check 8
        ("Cairo", "0", "2000.00", "INVALID_WEIGHT"),           # check 9: error beats free shipping
        ("Cairo", "-1", "300.00", "INVALID_WEIGHT"),           # edge case: negative weight
    ],
)
def test_errors(governorate, weight, total, code):
    with pytest.raises(ShippingError, match=code):
        shipping_fee(governorate, Decimal(weight), Decimal(total))


# The command on orders.csv: the six tricky rows
def test_command_on_orders_csv():
    result = subprocess.run(
        [sys.executable, "shipping.py", "orders.csv"],
        cwd=PROJECT, capture_output=True, text=True, encoding="utf-8",
    )
    lines = result.stdout.splitlines()
    assert len(lines) == 30                              # one line per order
    assert "ORD-001: 50.00 EGP" in lines                 # weight exactly 2.0
    assert "ORD-002: 75.00 EGP" in lines                 # weight 2.01
    assert "ORD-003: 0.00 EGP" in lines                  # total exactly 1500.00
    assert "ORD-004: 50.00 EGP" in lines                 # "  gIZa  "
    assert "ORD-005: ERROR UNKNOWN_GOVERNORATE" in lines # unknown governorate
    assert "ORD-006: ERROR INVALID_WEIGHT" in lines      # weight 0