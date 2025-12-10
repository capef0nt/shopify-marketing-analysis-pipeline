# Shopify Marketing Analysis Pipeline

A Python-based ETL pipeline to extract, transform, and prepare Shopify store data for marketing analysis and Power BI reporting.

The pipeline extracts raw data from the Shopify Admin API, persists raw JSON responses under `data/raw/`, transforms the data into analytics-ready CSV files under `data/processed/`, and produces dimensional tables designed for a star-schema in Power BI.

## Features

- **Shopify REST API extraction**: scripts to extract Orders (with line items), Customers, Products, and Variants. Raw responses are stored under `data/raw/` for reprocessing or audit.
- **Transformation layer**: converts raw JSON into cleaned CSV dimension and fact tables suitable for reporting and BI tools.
- **Power BI-ready model**: processed tables support dashboards for sales KPIs, customer segmentation, acquisition analysis, and LTV calculations.

## Produces

- `order_items.csv` — Fact table at the line-item level (quantities, prices, totals, order metadata, referring site, customer, and geographic fields).
- `customers_dim.csv` — Customer dimension with IDs, names, marketing preferences, total spent, total orders, and other Shopify metrics.
- `products_dim.csv` — Product metadata (title, identifiers, collections).
- `variants_dim.csv` — Variant-level details (variant title, ID, product association).

## Repository Structure

```
shopify-marketing-data-pipeline/
├─ src/
│  ├─ extract/
│  │  ├─ shopify_customers.py
│  │  ├─ shopify_orders.py
│  │  ├─ shopify_products.py
│  │  └─ utils.py
│  ├─ transform/
│  │  ├─ create_dim_date.py
│  │  ├─ transform_customers.py
│  │  ├─ transform_orders.py
│  │  └─ transform_products.py
│  └─ load/
│     └─ mongo_loader.py
├─ data/
│  ├─ raw/
│  │  ├─ customers_raw.json
│  │  ├─ orders_raw.json
│  │  └─ products_raw.json
│  └─ processed/
│     ├─ order_items.csv
│     ├─ customers_dim.csv
│     ├─ products_dim.csv
│     └─ variants_dim.csv
├─ docs/
├─ notebooks/
├─ tests/
├─ requirements.txt
└─ README.md
```

> Note: Filenames above reflect the current project layout; see the `src/` folder for exact module names.

## Setup

Prerequisites: Python 3.10+ (or appropriate version from `requirements.txt`) and a Shopify Admin API access token.

1. Clone the repository

```bash
git clone https://github.com/<your-username>/shopify-marketing-analysis-pipeline.git
cd shopify-marketing-analysis-pipeline
```

2. Create a virtual environment and install dependencies

PowerShell (Windows):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

macOS / Linux (bash):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Environment variables

Create a `.env` file (or set env vars) with the following values:

```
SHOPIFY_STORE_DOMAIN=<your-store.myshopify.com>
SHOPIFY_ACCESS_TOKEN=<your-admin-api-access-token>
SHOPIFY_API_VERSION=2025-10
```

4. Run extraction scripts

```bash
python src/extract/shopify_orders.py
python src/extract/shopify_customers.py
python src/extract/shopify_products.py
```

5. Run transformation scripts

```bash
python src/transform/transform_orders.py
python src/transform/transform_customers.py
python src/transform/transform_products.py
```

Processed CSVs will be written to `data/processed/`.

## Working with the data (Analyst Guide)

- The pipeline is modular so analysts can add calculated metrics either during transformation (Python) or inside Power BI (DAX).
- Typical analyst enhancements:
  - Custom LTV variants (profit, net revenue, tenure-based)
  - Repeat purchase / cohort analysis
  - Acquisition/source mapping using the `referring_site` field
  - Integrate ad spend (Meta, Google) for ROAS and CAC calculations

## Extending acquisition classification

The `referring_site` (or equivalent field) is included in the processed order/item datasets. Map referring domains to acquisition sources either:

- During transformation (Python): implement mapping logic in `src/transform/*` scripts.
- In Power BI (DAX): create a calculated column using `SWITCH`/`CONTAINSSTRING` logic.

## Operational metrics and other integrations

- You can enrich the processed tables with delivery times, fulfillment status, refunds, and inventory/stock data for operational dashboards.
- Consider loading processed CSVs into a data warehouse (Postgres, BigQuery) or a BI-ready DB for larger datasets.

## Future enhancements

- Schedule daily extraction with Airflow or a similar DAG scheduler.
- Add cloud storage (S3, GCS, Azure Blob) for raw/processed artifacts.
- Optional database load: Postgres, BigQuery, MongoDB.
- Provide simple API endpoints for internal stakeholders.

## Contributing

Contributions are welcome. For major changes, please open an issue to discuss your approach before submitting a pull request.

## License

This project is released under the MIT License.
