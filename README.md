# shopify-marketing-data-pipeline


End-to-end Shopify ETL pipeline built with Python & MongoDB, designed for ingesting raw order, product, and customer data, normalizing line items, and generating analytics-ready datasets for Power BI.

## Goals

- Ingest **Shopify orders, customers, and line items** (with full detail).
- Store **raw JSON** in MongoDB (data-lake style).
- Build **clean, analytics-ready tables** (sales by product, province, customer, etc.).
- Feed **Power BI** dashboards to help marketing:
  - Allocate budget by province / city.
  - Track new collection vs old products.
  - Monitor product life cycle.

## Tech Stack

- **Python** (ETL)
- **Shopify API** (data source)
- **MongoDB** (raw + curated layers)
- **Power BI** (dashboards)

## Structure

- `src/solo_pipeline/`
  - `config.py` – config loading (API keys, DB URL).
  - `shopify_client.py` – Shopify API wrapper (orders, customers, line items).
  - `mongo_client.py` – MongoDB connection helpers.
  - `extract_orders.py` – extraction of raw data into MongoDB.
  - `transform_orders.py` – building clean tables for BI.
  - `run_etl.py` – main entrypoint to run the pipeline.
- `notebooks/` – exploration & testing.
- `docs/` – architecture and design notes.

## Next Steps

1. Define configuration pattern (env vars / .env).
2. Implement basic Shopify client to fetch orders.
3. Save raw responses into MongoDB.
4. Build transformations for Power BI.

