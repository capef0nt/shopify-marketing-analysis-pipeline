from pathlib import Path
import json
import csv

# Resolve base dir as src/ (same pattern as orders script)
BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

ORDERS_PATH = RAW_DIR / "orders_raw.json"
ORDER_ITEMS_CSV = PROCESSED_DIR / "order_items.csv"


def load_orders() -> list[dict]:
    if not ORDERS_PATH.exists():
        raise FileNotFoundError(f"Orders file not found at {ORDERS_PATH}")

    with ORDERS_PATH.open("r", encoding="utf-8") as f:
        orders = json.load(f)

    if not isinstance(orders, list):
        raise ValueError("orders_raw.json is not a list of orders")

    return orders


def flatten_orders_to_line_items(orders: list[dict]) -> list[dict]:
    rows: list[dict] = []

    for order in orders:
        order_id = order.get("id")
        order_name = order.get("name")
        created_at = order.get("created_at")
        processed_at = order.get("processed_at")
        financial_status = order.get("financial_status")
        fulfillment_status = order.get("fulfillment_status")
        total_price = order.get("total_price")
        currency = order.get("currency")
        source_name = order.get("source_name")
        customer = order.get("customer") or {}
        customer_id = customer.get("id")
        referring_site = order.get("referring_site")

        shipping_address = order.get("shipping_address") or {}
        billing_address = order.get("billing_address") or {}

        shipping_city = shipping_address.get("city")
        shipping_province = shipping_address.get("province")
        shipping_country = shipping_address.get("country_code")
        billing_city = billing_address.get("city")
        billing_province = billing_address.get("province")
        billing_country = billing_address.get("country_code")

        for li in order.get("line_items", []):
            quantity = li.get("quantity") or 0
            price = li.get("price") or "0"
            try:
                line_total = float(price) * float(quantity)
            except Exception:
                line_total = None

            row = {
                "order_id": order_id,
                "order_name": order_name,
                "order_created_at": created_at,
                "order_processed_at": processed_at,
                "financial_status": financial_status,
                "fulfillment_status": fulfillment_status,
                "total_price": total_price,
                "currency": currency,
                "source_name": source_name,
                "referring_site": referring_site,
                "customer_id": customer_id,
                "shipping_city": shipping_city,
                "shipping_province": shipping_province,
                "shipping_country": shipping_country,
                "billing_city": billing_city,
                "billing_province": billing_province,
                "billing_country": billing_country,
                "line_item_id": li.get("id"),
                "product_id": li.get("product_id"),
                "variant_id": li.get("variant_id"),
                "sku": li.get("sku"),
                "product_title": li.get("title"),
                "variant_title": li.get("variant_title"),
                "quantity": quantity,
                "price": price,
                "line_total": line_total,
                
            }

            rows.append(row)

    return rows


def save_order_items_csv(rows: list[dict]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    if not rows:
        print("No line items to save")
        return

    fieldnames = list(rows[0].keys())

    with ORDER_ITEMS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} line items to {ORDER_ITEMS_CSV}")


if __name__ == "__main__":
    orders = load_orders()
    line_items = flatten_orders_to_line_items(orders)
    save_order_items_csv(line_items)