from pathlib import Path
import csv
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

ORDER_ITEMS_CSV = RAW_DIR / "order_items.csv"
DIM_DATE_CSV = PROCESSED_DIR / "dim_date.csv"


def parse_order_dates() -> list[datetime]:
    dates: list[datetime] = []

    if not ORDER_ITEMS_CSV.exists():
        raise FileNotFoundError(f"order_items.csv not found at {ORDER_ITEMS_CSV}")

    with ORDER_ITEMS_CSV.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw = row.get("order_created_at")
            if not raw:
                continue

            try:
                dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                dates.append(dt.date())
            except Exception:
                continue

    if not dates:
        raise ValueError("No valid order_created_at values found in order_items.csv")

    unique_dates = sorted(set(dates))
    return unique_dates


def build_date_range(min_date: datetime, max_date: datetime) -> list[datetime]:
    days: list[datetime] = []
    current = min_date
    while current <= max_date:
        days.append(current)
        current += timedelta(days=1)
    return days


def generate_dim_date():
    unique_dates = parse_order_dates()
    min_date = unique_dates[0]
    max_date = unique_dates[-1]

    full_range = build_date_range(min_date, max_date)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with DIM_DATE_CSV.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "date_key",
            "date",
            "year",
            "month",
            "month_name",
            "day",
            "weekday",
            "is_weekend",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for d in full_range:
            date_key = int(d.strftime("%Y%m%d"))
            writer.writerow(
                {
                    "date_key": date_key,
                    "date": d.isoformat(),
                    "year": d.year,
                    "month": d.month,
                    "month_name": d.strftime("%B"),
                    "day": d.day,
                    "weekday": d.strftime("%A"),
                    "is_weekend": d.weekday() >= 5,
                }
            )

    print(f"Saved dim_date with {len(full_range)} rows to {DIM_DATE_CSV}")


if __name__ == "__main__":
    generate_dim_date()
