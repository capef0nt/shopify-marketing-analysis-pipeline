import json
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data/raw/products_raw.json"
OUTPUT_DIR = BASE_DIR / "data/processed"
PRODUCTS_CSV = OUTPUT_DIR / "products_dim.csv"
VARIANTS_CSV = OUTPUT_DIR / "variants_dim.csv"

def load_products():
    with RAW_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)

def transform_products(products):
    product_rows = []
    variant_rows = []

    for p in products:
        product_rows.append({
            "product_id": p.get("id"),
            "title": p.get("title"),
            "product_type": p.get("product_type"),
            "created_at": p.get("created_at"),
            "published_at": p.get("published_at"),
            "status": p.get("status"),
            "tags": p.get("tags")
        })

        for v in p.get("variants", []):
            variant_rows.append({
                "variant_id": v.get("id"),
                "product_id": p.get("id"),
                "sku": v.get("sku"),
                "variant_title": v.get("title"),
                "price": v.get("price"),
                "option1": v.get("option1"),
                "option2": v.get("option2"),
                "option3": v.get("option3"),
            })

    return product_rows, variant_rows

def save_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    products = load_products()
    product_rows, variant_rows = transform_products(products)

    save_csv(product_rows, PRODUCTS_CSV)
    save_csv(variant_rows, VARIANTS_CSV)

    print("Saved products_dim and variants_dim 🚀")
