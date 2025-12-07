from pathlib import Path
import json
import csv

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PRODUCTS_PATH = RAW_DIR / "products_raw.json"
PRODUCTS_DIM_CSV = PROCESSED_DIR / "products_dim.csv"


def load_products() -> list[dict]:
    if not PRODUCTS_PATH.exists():
        raise FileNotFoundError(f"Products file not found at {PRODUCTS_PATH}")

    with PRODUCTS_PATH.open("r", encoding="utf-8") as f:
        products = json.load(f)

    if not isinstance(products, list):
        raise ValueError("products_raw.json is not a list of products")

    return products


def build_products_dim(products: list[dict]) -> list[dict]:
    rows: list[dict] = []

    for p in products:
        product_id = p.get("id")
        title = p.get("title")
        handle = p.get("handle")
        product_type = p.get("product_type")
        status = p.get("status")
        vendor = p.get("vendor")
        tags = p.get("tags") or ""

        created_at = p.get("created_at")
        updated_at = p.get("updated_at")
        published_at = p.get("published_at")

        variants = p.get("variants") or []
        first_variant = variants[0] if variants else {}
        default_price = first_variant.get("price")
        default_sku = first_variant.get("sku")

        row = {
            "product_id": product_id,
            "title": title,
            "handle": handle,
            "product_type": product_type,
            "status": status,
            "vendor": vendor,
            "tags": tags,
            "created_at": created_at,
            "updated_at": updated_at,
            "published_at": published_at,
            "default_price": default_price,
            "default_sku": default_sku,
        }

        rows.append(row)

    return rows


def save_products_dim(rows: list[dict]) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    if not rows:
        print("No products to save")
        return

    fieldnames = list(rows[0].keys())

    with PRODUCTS_DIM_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} products to {PRODUCTS_DIM_CSV}")


if __name__ == "__main__":
    products = load_products()
    products_dim = build_products_dim(products)
    save_products_dim(products_dim)
