import os
import json
from pathlib import Path
from typing import List, Dict, Any

import requests
from dotenv import load_dotenv

# Load env from project root
BASE_DIR = Path(__file__).resolve().parents[1]
env_path = BASE_DIR / ".env"
load_dotenv(env_path)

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


def get_next_page_url(link_header: str | None) -> str | None:
    # Parse Shopify Link header to get the next page URL
    if not link_header:
        return None

    parts = link_header.split(",")
    for part in parts:
        segment = part.strip()
        if 'rel="next"' in segment:
            start = segment.find("<") + 1
            end = segment.find(">")
            return segment[start:end]
    return None


def fetch_all_products(limit: int = 250) -> List[Dict[str, Any]]:
    # Fetch all products with cursor-based pagination
    products: List[Dict[str, Any]] = []

    url = f"{BASE_URL}/products.json?limit={limit}"

    while url:
        print(f"Fetching: {url}")
        resp = requests.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()

        data = resp.json()
        batch = data.get("products", [])
        products.extend(batch)

        link_header = resp.headers.get("Link")
        url = get_next_page_url(link_header)

        print(f"Fetched {len(batch)} products, total so far: {len(products)}")

    return products


def save_products_to_json(products: List[Dict[str, Any]]) -> None:
    # Save raw products to src/data/raw/products_raw.json
    output_path = BASE_DIR / "data" / "raw" / "products_raw.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(products)} products to {output_path}")


if __name__ == "__main__":
    products = fetch_all_products()
    save_products_to_json(products)
