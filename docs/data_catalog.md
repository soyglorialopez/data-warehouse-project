# Data Catalog — Data Warehouse Project

## Overview

This catalog documents all data assets in the warehouse, organized by layer of the **Medallion Architecture** (Bronze → Silver → Gold).

- **Database:** `DataWarehouse` (PostgreSQL)
- **Sources:** CRM system, ERP system
- **Last updated:** 2026-02-28

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  SOURCE SYSTEMS                                                 │
│  ┌──────────────────────┐   ┌──────────────────────┐           │
│  │  CRM                 │   │  ERP                 │           │
│  │  cust_info.csv       │   │  CUST_AZ12.csv       │           │
│  │  sales_details.csv   │   │  LOC_A101.csv        │           │
│  │  prd_info.csv        │   │  PX_CAT_G1V2.csv     │           │
│  └──────────┬───────────┘   └──────────┬───────────┘           │
└─────────────┼─────────────────────────┼─────────────────────────┘
              ▼                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  BRONZE  (raw ingestion, no transformations)                    │
│  crm_cust_info  |  crm_sales_details  |  crm_prd_info          │
│  erp_cust_az12  |  erp_loc_a101       |  erp_px_cat_g1v2       │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  SILVER  (cleaned, deduplicated, type-cast, standardized)       │
│  crm_cust_info  |  crm_sales_details  |  crm_prd_info          │
│  erp_cust_az12  |  erp_loc_a101       |  erp_px_cat_g1v2       │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  GOLD  (business-ready views, star schema)                      │
│  dim_customers  |  dim_products  |  fact_sales                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Bronze Layer

> Raw data loaded directly from source files. No transformations applied. Serves as the historical record of what was received from source systems.

### `bronze.crm_cust_info`

- **Source file:** `datasets/source_crm/cust_info.csv`
- **Description:** Raw customer records from the CRM system.

| Column | Type | Description |
|---|---|---|
| `cst_id` | INTEGER | Customer unique identifier (natural key from CRM) |
| `cst_key` | VARCHAR(50) | Alternate customer key used to join with ERP |
| `cst_firstname` | VARCHAR(100) | Customer first name (may contain leading/trailing spaces) |
| `cst_lastname` | VARCHAR(100) | Customer last name (may contain leading/trailing spaces) |
| `cst_marital_status` | VARCHAR(10) | Marital status — raw coded values: `S`, `M`, or NULL |
| `cst_gndr` | VARCHAR(10) | Gender — raw coded values: `M`, `F`, or NULL |
| `cst_create_date` | DATE | Date the customer record was created in CRM |

---

### `bronze.crm_sales_details`

- **Source file:** `datasets/source_crm/sales_details.csv`
- **Description:** Raw sales transaction records from the CRM system.

| Column | Type | Description |
|---|---|---|
| `sls_ord_num` | VARCHAR(50) | Sales order number |
| `sls_prd_key` | VARCHAR(50) | Product key referenced in the order |
| `sls_cust_id` | INTEGER | Customer ID referenced in the order |
| `sls_order_dt` | INTEGER | Order date in raw `YYYYMMDD` integer format |
| `sls_ship_dt` | INTEGER | Shipment date in raw `YYYYMMDD` integer format |
| `sls_due_dt` | INTEGER | Due date in raw `YYYYMMDD` integer format |
| `sls_sales` | NUMERIC(18,2) | Total sale amount (may be inconsistent with qty × price) |
| `sls_quantity` | INTEGER | Quantity of units sold |
| `sls_price` | NUMERIC(18,2) | Unit price |

---

### `bronze.crm_prd_info`

- **Source file:** `datasets/source_crm/prd_info.csv`
- **Description:** Raw product catalog from the CRM system.

| Column | Type | Description |
|---|---|---|
| `prd_id` | INTEGER | Product unique identifier |
| `prd_key` | VARCHAR(50) | Product key — raw value encodes category prefix (e.g. `CO_AR-123`) |
| `prd_nm` | VARCHAR(200) | Product name |
| `prd_cost` | NUMERIC(18,2) | Product cost |
| `prd_line` | VARCHAR(10) | Product line — raw coded values: `R`, `M`, `S`, `T` |
| `prd_start_dt` | DATE | Date the product version became active |
| `prd_end_dt` | DATE | Date the product version was retired (NULL = still active) |

---

### `bronze.erp_cust_az12`

- **Source file:** `datasets/source_erp/CUST_AZ12.csv`
- **Description:** Raw customer demographic data from the ERP system.

| Column | Type | Description |
|---|---|---|
| `cid` | VARCHAR(50) | Customer ID — may include `NAS` prefix that must be stripped |
| `bdate` | DATE | Customer birthdate (may include future dates) |
| `gen` | VARCHAR(20) | Gender — raw coded values: `M`, `F`, or NULL |

---

### `bronze.erp_loc_a101`

- **Source file:** `datasets/source_erp/LOC_A101.csv`
- **Description:** Raw customer location (country) data from the ERP system.

| Column | Type | Description |
|---|---|---|
| `cid` | VARCHAR(50) | Customer ID — may contain `-` dashes that must be removed |
| `cntry` | VARCHAR(100) | Country — raw values include `DE`, `US`, `USA`, empty strings, `NULL` |

---

### `bronze.erp_px_cat_g1v2`

- **Source file:** `datasets/source_erp/PX_CAT_G1V2.csv`
- **Description:** Raw product category hierarchy from the ERP system.

| Column | Type | Description |
|---|---|---|
| `id` | VARCHAR(50) | Category ID — may include `CAT_` prefix that must be stripped |
| `cat` | VARCHAR(100) | Category name (may contain extra whitespace) |
| `subcat` | VARCHAR(100) | Subcategory name (may contain extra whitespace) |
| `maintenance` | VARCHAR(10) | Maintenance flag |

---

## Silver Layer

> Cleaned and standardized data. Deduplication, type casting, value normalization, and referential integrity rules are applied here. All tables include a `dwh_create_date` audit column.

### `silver.crm_cust_info`

- **Source:** `bronze.crm_cust_info`
- **Transformations:**
  - Deduplicated on `cst_id`, keeping the most recent record by `cst_create_date`
  - Rows with NULL `cst_id` dropped
  - `cst_firstname` and `cst_lastname` trimmed of whitespace
  - `cst_marital_status`: `S` → `Single`, `M` → `Married`, NULL → `n/a`
  - `cst_gndr`: `M` → `Male`, `F` → `Female`, NULL → `n/a`

| Column | Type | Description |
|---|---|---|
| `cst_id` | INTEGER | Customer unique identifier (deduplicated) |
| `cst_key` | VARCHAR(50) | Alternate customer key for ERP joins |
| `cst_firstname` | VARCHAR(100) | First name, trimmed |
| `cst_lastname` | VARCHAR(100) | Last name, trimmed |
| `cst_marital_status` | VARCHAR(10) | `Single`, `Married`, or `n/a` |
| `cst_gndr` | VARCHAR(10) | `Male`, `Female`, or `n/a` |
| `cst_create_date` | DATE | Original CRM record creation date |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

### `silver.crm_sales_details`

- **Source:** `bronze.crm_sales_details`
- **Transformations:**
  - Date columns (`sls_order_dt`, `sls_ship_dt`, `sls_due_dt`) parsed from `YYYYMMDD` integer to `DATE`; invalid values (0, non-8-digit) set to NULL
  - `sls_sales` recalculated as `sls_quantity × |sls_price|` when NULL, ≤ 0, or inconsistent

| Column | Type | Description |
|---|---|---|
| `sls_ord_num` | VARCHAR(50) | Sales order number |
| `sls_prd_key` | VARCHAR(50) | Product key |
| `sls_cust_id` | INTEGER | Customer ID |
| `sls_order_dt` | DATE | Order date (parsed and validated) |
| `sls_ship_dt` | DATE | Shipment date (parsed and validated) |
| `sls_due_dt` | DATE | Due date (parsed and validated) |
| `sls_sales` | NUMERIC(18,2) | Corrected total sale amount |
| `sls_quantity` | INTEGER | Quantity sold |
| `sls_price` | NUMERIC(18,2) | Unit price |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

### `silver.crm_prd_info`

- **Source:** `bronze.crm_prd_info`
- **Transformations:**
  - `cat_id` extracted from first 5 characters of `prd_key` (dashes replaced with underscores)
  - `prd_key` trimmed to strip category prefix
  - `prd_line`: `R` → `Road`, `M` → `Mountain`, `S` → `Other Sales`, `T` → `Touring`, NULL → `n/a`
  - `prd_end_dt` derived by SCD Type 2 logic: set to the day before the next version's `prd_start_dt`

| Column | Type | Description |
|---|---|---|
| `prd_id` | INTEGER | Product unique identifier |
| `cat_id` | VARCHAR(50) | Category ID extracted from product key |
| `prd_key` | VARCHAR(50) | Product key (prefix stripped) |
| `prd_nm` | VARCHAR(200) | Product name |
| `prd_cost` | NUMERIC | Product cost |
| `prd_line` | VARCHAR(50) | `Road`, `Mountain`, `Other Sales`, `Touring`, or `n/a` |
| `prd_start_dt` | DATE | Version start date |
| `prd_end_dt` | DATE | Version end date (NULL = current active version) |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

### `silver.erp_cust_az12`

- **Source:** `bronze.erp_cust_az12`
- **Transformations:**
  - `cid`: `NAS` prefix stripped when present
  - `bdate`: future dates set to NULL
  - `gen`: `M` → `Male`, `F` → `Female`, NULL → `n/a`

| Column | Type | Description |
|---|---|---|
| `cid` | VARCHAR(50) | Customer ID (normalized, matches `cst_key` in CRM) |
| `bdate` | DATE | Birthdate (validated, no future dates) |
| `gen` | VARCHAR(20) | `Male`, `Female`, or `n/a` |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

### `silver.erp_loc_a101`

- **Source:** `bronze.erp_loc_a101`
- **Transformations:**
  - `cid`: dashes removed
  - `cntry`: `DE` → `Germany`, `US`/`USA` → `UNITED STATED`, empty/`NULL` → `n/a`

| Column | Type | Description |
|---|---|---|
| `cid` | VARCHAR(50) | Customer ID (normalized, matches `cst_key` in CRM) |
| `cntry` | VARCHAR(100) | Full country name, standardized |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

### `silver.erp_px_cat_g1v2`

- **Source:** `bronze.erp_px_cat_g1v2`
- **Transformations:**
  - `id`: `CAT_` prefix stripped when present
  - `cat` and `subcat`: whitespace trimmed

| Column | Type | Description |
|---|---|---|
| `id` | VARCHAR(50) | Category ID (normalized, matches `cat_id` in `crm_prd_info`) |
| `cat` | VARCHAR(100) | Category name (trimmed) |
| `subcat` | VARCHAR(100) | Subcategory name (trimmed) |
| `maintenance` | VARCHAR(10) | Maintenance flag |
| `dwh_create_date` | DATE | Date the record was loaded into the warehouse |

---

## Gold Layer

> Business-ready views built on top of Silver. Implements a **star schema** with surrogate keys. Used directly for reporting and analytics.

### `gold.dim_customers` (VIEW)

- **Type:** Dimension
- **Description:** Conformed customer dimension integrating CRM and ERP data. CRM is the master for gender when available.
- **Sources:** `silver.crm_cust_info`, `silver.erp_cust_az12`, `silver.erp_loc_a101`

| Column | Type | Description |
|---|---|---|
| `customer_key` | INTEGER | Surrogate key (generated via `ROW_NUMBER`) |
| `customer_id` | INTEGER | Natural key from CRM (`cst_id`) |
| `customer_number` | VARCHAR(50) | Alternate customer key (`cst_key`) |
| `first_name` | VARCHAR(100) | Customer first name |
| `last_name` | VARCHAR(100) | Customer last name |
| `country` | VARCHAR(100) | Country from ERP location data |
| `marital_status` | VARCHAR(10) | `Single`, `Married`, or `n/a` |
| `gender` | VARCHAR(10) | CRM gender preferred; falls back to ERP gender; `n/a` if unknown |
| `birthdate` | DATE | Birthdate from ERP demographics |
| `create_date` | DATE | CRM record creation date |

---

### `gold.dim_products` (VIEW)

- **Type:** Dimension
- **Description:** Active product dimension with full category hierarchy. Only current product versions are included (`prd_end_dt IS NULL`).
- **Sources:** `silver.crm_prd_info`, `silver.erp_px_cat_g1v2`

| Column | Type | Description |
|---|---|---|
| `product_key` | INTEGER | Surrogate key (generated via `ROW_NUMBER`) |
| `product_id` | INTEGER | Natural key from CRM (`prd_id`) |
| `product_number` | VARCHAR(50) | Product key used in sales joins |
| `product_name` | VARCHAR(200) | Product name |
| `category_id` | VARCHAR(50) | Category ID (bridge to ERP categories) |
| `category` | VARCHAR(100) | Category name from ERP |
| `subcategory` | VARCHAR(100) | Subcategory name from ERP |
| `maintenance` | VARCHAR(10) | Maintenance flag from ERP |
| `cost` | NUMERIC | Product cost |
| `product_line` | VARCHAR(50) | `Road`, `Mountain`, `Other Sales`, `Touring`, or `n/a` |
| `start_date` | DATE | Date this product version became active |

---

### `gold.fact_sales` (VIEW)

- **Type:** Fact
- **Description:** Sales transactions grain (one row per order line). References dimension surrogate keys for use in star schema queries.
- **Sources:** `silver.crm_sales_details`, `gold.dim_products`, `gold.dim_customers`

| Column | Type | Description |
|---|---|---|
| `order_number` | VARCHAR(50) | Sales order number |
| `product_key` | INTEGER | FK → `gold.dim_products.product_key` |
| `customer_key` | INTEGER | FK → `gold.dim_customers.customer_key` |
| `order_date` | DATE | Date the order was placed |
| `ship_date` | DATE | Date the order was shipped |
| `due_date` | DATE | Date the order was due |
| `sales` | NUMERIC(18,2) | Total sale amount |
| `quantity` | INTEGER | Quantity sold |
| `price` | NUMERIC(18,2) | Unit price |

---

## Data Lineage Summary

```
datasets/source_crm/cust_info.csv     → bronze.crm_cust_info     → silver.crm_cust_info     ──┐
datasets/source_erp/CUST_AZ12.csv     → bronze.erp_cust_az12     → silver.erp_cust_az12     ──┼──► gold.dim_customers
datasets/source_erp/LOC_A101.csv      → bronze.erp_loc_a101      → silver.erp_loc_a101      ──┘

datasets/source_crm/prd_info.csv      → bronze.crm_prd_info      → silver.crm_prd_info      ──┐
datasets/source_erp/PX_CAT_G1V2.csv   → bronze.erp_px_cat_g1v2   → silver.erp_px_cat_g1v2  ──┴──► gold.dim_products

datasets/source_crm/sales_details.csv → bronze.crm_sales_details → silver.crm_sales_details ──────► gold.fact_sales
                                                                                      gold.dim_products ──┘
                                                                                      gold.dim_customers ─┘
```