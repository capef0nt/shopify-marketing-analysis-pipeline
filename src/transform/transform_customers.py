from pathlib import Path
import json
import csv

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

CUSTOMERS_CSV = PROCESSED_DIR / "customers_dim.csv"


def load_latest_customers() -> list[dict]:
    customer_files = sorted(RAW_DIR.glob("customers_*.json"))
    if not customer_files:
        raise FileNotFoundError(f"No customers_*.json files found in {RAW_DIR}")

    latest_file = customer_files[-1]
    print(f"Loading customers from {latest_file}")

    with latest_file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("Customers JSON is not a list")

    return data


def flatten_customers(customers: list[dict]) -> list[dict]:
    rows: list[dict] = []

    for c in customers:
        default_address = c.get("default_address") or {}

        row = {
            "customer_id": c.get("id"),
            "first_name": c.get("first_name"),
            "last_name": c.get("last_name"),
            "email": c.get("email"),
            "phone": c.get("phone"),
            "accepts_email_marketing": c.get("accepts_marketing"),
            "total_spent": c.get("total_spent"),
            "orders_count": c.get("orders_count"),
            "state": c.get("state"),
            "created_at": c.get("created_at"),
            "updated_at": c.get("updated_at"),
            "tags": c.get("tags"),
            "default_company": default_address.get("company"),
            "default_address1": default_address.get("address1"),
            "default_address2": default_address.get("address2"),
            "default_city": default_address.get("city"),
            "default_province": default_address.get("province"),
            "default_country": default_address.get("country"),
            "default_country_code": default_address.get("country_code"),
            "default_zip": default_address.get("zip"),
            "default_phone": default_address.get("phone"),
        }

        rows.append(row)

    return rows


def save_customers_csv(rows: list[dict]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    if not rows:
        print("No customers to save")
        return

    fieldnames = list(rows[0].keys())

    with CUSTOMERS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} customers to {CUSTOMERS_CSV}")


if __name__ == "__main__":
    customers = load_latest_customers()
    rows = flatten_customers(customers)
    save_customers_csv(rows)
