import csv
import random
from decimal import Decimal
from pathlib import Path


random.seed(42)

COLUMNS = ("order_id", "customer_name", "governorate", "weight_kg", "order_total")
CUSTOMERS = (
    "Mariam Hassan",
    "Omar Ali",
    "Nour El-Din",
    "Layla Mahmoud",
    "يوسف أحمد",
    "فاطمة حسن",
    "مريم علي",
    "عمر محمود",
)
GOVERNORATES = (
    "Cairo",
    "Giza",
    "Alexandria",
    "Qalyubia",
    "Sharqia",
    "Gharbia",
    "Dakahlia",
    "Beheira",
    "Monufia",
    "Aswan",
    "Luxor",
    "Qena",
    "Sohag",
    "Assiut",
    "Minya",
    "Red Sea",
    "Matrouh",
)
WEIGHTS = ("0.50", "1.00", "1.25", "1.50", "1.99", "2.00", "2.50", "3.25", "4.00")


def main():
    rows = []
    for number in range(1, 31):
        order_total = Decimal(random.randint(5000, 200000)) / 100
        rows.append(
            {
                "order_id": f"ORD-{number:03}",
                "customer_name": random.choice(CUSTOMERS),
                "governorate": random.choice(GOVERNORATES),
                "weight_kg": random.choice(WEIGHTS),
                "order_total": f"{order_total:.2f}",
            }
        )

    rows[0]["weight_kg"] = "2.00"
    rows[0]["order_total"] = "300.00"  # below 1500 so free shipping doesn't hide the 2.0 kg rule
    rows[1]["weight_kg"] = "2.01"
    rows[2]["order_total"] = "1500.00"
    rows[3]["governorate"] = "  gIZa  "
    rows[4]["governorate"] = "Damietta"
    rows[5]["weight_kg"] = "0"

    output_path = Path(__file__).with_name("orders.csv")
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
