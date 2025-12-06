import os
import json
from datetime import datetime
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load env variables
load_dotenv()

STORE_DOMAIN = os.getenv("SHOPIFY_STORE_DOMAIN")
ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN")
API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2025-10")

if not STORE_DOMAIN or not ACCESS_TOKEN:
    raise RuntimeError("Missing SHOPIFY_STORE_DOMAIN or SHOPIFY_ACCESS_TOKEN in .env")

BASE_URL = f"https://{STORE_DOMAIN}/admin/api/{API_VERSION}"
HEADERS = {
    "X-Shopify-Access-Token": ACCESS_TOKEN,
    "Content-Type": "application/json",
}


def get_next_page_url(link_header: str):
    if not link_header:
        return None

    parts = link_header.split(",")
    for part in parts:
        part = part.strip()
        if 'rel="next"' in part:
            start = part.find("<") + 1
            end = part.find(">")
            return part[start:end]
    return None


def fetch_all_customers(limit: int = 250):
    customers = []
    url = f"{BASE_URL}/customers.json?limit={limit}"

    while url:
        print(f"Fetching: {url}")
        resp = requests.get(url, headers=HEADERS)
        resp.raise_for_status()

        data = resp.json()
        batch = data.get("customers", [])
        customers.extend(batch)

        link_header = resp.headers.get("Link")
        url = get_next_page_url(link_header)

    return customers


def save_customers_to_json(customers, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(customers, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(customers)} customers to {output_path}")


if __name__ == "__main__":
    customers = fetch_all_customers()

    base_dir = Path(__file__).resolve().parents[1]
    output_file = base_dir / "data" / "raw" / "customers_raw.json"

    save_customers_to_json(customers, output_file)
