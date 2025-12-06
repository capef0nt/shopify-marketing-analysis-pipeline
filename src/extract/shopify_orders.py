import os
import json
import requests
from dotenv import load_dotenv
from pathlib import Path
from typing import List, Dict, Any

# Load env vars
BASE_DIR = Path(__file__).resolve().parents[1]
env_path = BASE_DIR / ".env"
load_dotenv(env_path)

shopify_store_domain = os.getenv("SHOPIFY_STORE_DOMAIN")
shopify_access_token = os.getenv("SHOPIFY_ACCESS_TOKEN")

if not shopify_store_domain or not shopify_access_token:
    raise RuntimeError("Missing SHOPIFY_STORE_DOMAIN or SHOPIFY_ACCESS_TOKEN in .env")

# Shopify Admin REST API base
BASE_URL = f"https://{shopify_store_domain}/admin/api/2025-10"


def fetch_orders(limit: int = 250, status: str = "any") -> List[Dict[str, Any]]:
    # limit is per page (Shopify max 250). We paginate until there are no more orders.
    all_orders: List[Dict[str, Any]] = []
    endpoint = f"{BASE_URL}/orders.json"
    params = {
        "limit": limit,
        "status": status,
        "order": "id asc",
    }

    last_id = None

    while True:
        if last_id is not None:
            params["since_id"] = last_id

        response = requests.get(
            endpoint,
            headers={"X-Shopify-Access-Token": shopify_access_token},
            params=params,
            timeout=30,
        )

        if response.status_code != 200:
            print("Error fetching orders:", response.status_code, response.text)
            break

        data = response.json()
        orders = data.get("orders", [])

        if not orders:
            break

        all_orders.extend(orders)
        last_id = orders[-1]["id"]

        print(f"Fetched {len(orders)} orders, total so far: {len(all_orders)}")

        if len(orders) < limit:
            break

    return all_orders


def save_orders_to_json(orders: List[Dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(orders)} orders to {output_path}")


if __name__ == "__main__":
    orders = fetch_orders()
    output_file = BASE_DIR / "data" / "raw" / "orders_raw.json"
    save_orders_to_json(orders, output_file)
