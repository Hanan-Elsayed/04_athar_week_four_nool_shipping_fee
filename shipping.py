import csv
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING

class ShippingError(Exception):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


_BASE_FEES = {
    "cairo": Decimal("50"),
    "giza": Decimal("50"),
    "alexandria": Decimal("65"),
    "qalyubia": Decimal("65"),
    "sharqia": Decimal("65"),
    "gharbia": Decimal("65"),
    "dakahlia": Decimal("65"),
    "beheira": Decimal("65"),
    "monufia": Decimal("65"),
    "aswan": Decimal("85"),
    "luxor": Decimal("85"),
    "qena": Decimal("85"),
    "sohag": Decimal("85"),
    "assiut": Decimal("85"),
    "minya": Decimal("85"),
    "red sea": Decimal("85"),
    "matrouh": Decimal("85"),
}


def shipping_fee(
    governorate: str, weight_kg: Decimal, order_total: Decimal
) -> Decimal:
    base_fee = _BASE_FEES.get(governorate.strip().casefold())
    if base_fee is None:
        raise ShippingError("UNKNOWN_GOVERNORATE")
    if weight_kg <= 0:
        raise ShippingError("INVALID_WEIGHT")
    if order_total >= Decimal("1500.00"):
        return Decimal("0.00")

    extra_kg = max(
        Decimal("0"),
        (weight_kg - Decimal("2")).to_integral_value(rounding=ROUND_CEILING),
    )
    return (base_fee + extra_kg * Decimal("10")).quantize(Decimal("0.01"))

def main(path: str) -> int:
    """Read the orders CSV at path and print one line per order, as in SPEC.md."""
    with open(path, encoding="utf-8", newline="") as csvfile:    
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                fee = shipping_fee(
                    row["governorate"],
                    Decimal(row["weight_kg"]),
                    Decimal(row["order_total"]),
                )
                print(f"{row['order_id']}: {fee} EGP")
            except ShippingError as e:
                print(f"{row['order_id']}: ERROR {e.code}")
            except InvalidOperation:
                print(f"{row['order_id']}: ERROR INVALID_NUMBER")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))



    
            
    


