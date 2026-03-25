# Data Warehouse Project

A Python-based ETL pipeline implementing the **Medallion Architecture** (Bronze → Silver → Gold) to integrate CRM and ERP data into a star schema optimized for reporting and analytics.

## Architecture

```
CRM CSVs (3 files) ─→ Bronze CRM (3 tables) ─→ Silver CRM (3 tables) ─┐
ERP CSVs (3 files) ─→ Bronze ERP (3 tables) ─→ Silver ERP (3 tables) ─┤
                                                                        └─→ Gold: dim_customers
                                                                             Gold: dim_products
                                                                             Gold: fact_sales
```

| Layer | Purpose | Tables |
|-------|---------|--------|
| **Bronze** | Raw ingestion from CSV sources, no transformations | 6 tables |
| **Silver** | Cleaned, deduplicated, standardized data | 6 tables |
| **Gold** | Star schema views for reporting | 2 dimensions + 1 fact |

## Tech Stack

- **Python** 3.12
- **PostgreSQL** — data warehouse storage
- **Pandas** — data processing and CSV ingestion
- **psycopg2** — PostgreSQL adapter
- **python-dotenv** — environment configuration

## Project Structure

```
data_warehouse_proyect/
├── main.py                      # ETL orchestrator (CLI entry point)
├── requirements.txt
├── .env.example                 # Environment variable template
│
├── src/
│   ├── bronze/load_bronze.py    # CSV → Bronze tables
│   ├── silver/transform_silver.py  # Bronze → Silver (cleaning & standardization)
│   ├── gold/build_gold.py       # Silver → Gold views (star schema)
│   ├── database/init_db.py      # Schema and table initialization
│   ├── config/settings.py       # Configuration and env vars
│   └── utils/db_utils.py        # Database helpers
│
├── sql/
│   ├── schemas/                 # Schema creation scripts
│   └── tables/                  # Table definitions (bronze & silver)
│
├── datasets/
│   ├── source_crm/              # cust_info.csv, sales_details.csv, prd_info.csv
│   └── source_erp/              # CUST_AZ12.csv, LOC_A101.csv, PX_CAT_G1V2.csv
│
├── docs/
│   └── data_catalog.md          # Full data catalog and field documentation
├── logs/                        # Runtime logs
└── tests/
```

## Setup

### 1. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure database connection

```bash
cp .env.example .env
```

Edit `.env` with your PostgreSQL credentials:

```env
PG_HOST=localhost
PG_PORT=5432
PG_DATABASE=your_database
PG_USERNAME=your_username
PG_PASSWORD=your_password
```

### 3. Initialize the database

```bash
python main.py --layer bronze
```

This creates the schemas and tables, then loads source data.

## Usage

```bash
# Run the full pipeline
python main.py

# Run a specific layer only
python main.py --layer bronze
python main.py --layer silver
python main.py --layer gold
```

## Data Model

### Gold Layer (Star Schema)

**`dim_customers`** — Conformed customer dimension joining CRM and ERP data
- `customer_key` (surrogate key), customer ID, name, country, marital status, gender, birthdate

**`dim_products`** — Active product dimension with category hierarchy (SCD Type 1)
- `product_key` (surrogate key), product name, category, subcategory, cost, line

**`fact_sales`** — Sales transaction fact table
- `customer_key`, `product_key`, order date, ship date, due date, sales amount, quantity, price

### Key Transformations (Silver Layer)

- Customer deduplication on `cst_id` (latest record wins)
- Date parsing from `YYYYMMDD` integer format
- Missing/invalid sales amounts recalculated from quantity × price
- SCD Type 2 effective dating for product history
- Country code standardization and invalid birthdate filtering

## Documentation

See [docs/data_catalog.md](docs/data_catalog.md) for full field-level documentation, business rules, and data lineage.
