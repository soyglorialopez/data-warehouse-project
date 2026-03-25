/*
    Silver Table: CRM Sales Details
    Source: datasets/source_crm/sales_details.csv
*/

DROP TABLE IF EXISTS silver.crm_sales_details;

CREATE TABLE silver.crm_sales_details (
    sls_ord_num     VARCHAR(50),
    sls_prd_key     VARCHAR(50),
    sls_cust_id     INTEGER,
    sls_order_dt    DATE,  -- Raw format from source (YYYYMMDD as integer)
    sls_ship_dt     DATE,
    sls_due_dt      DATE,
    sls_sales       NUMERIC(18,2),
    sls_quantity    INTEGER,
    sls_price       NUMERIC(18,2),
    dwh_create_date DATE DEFAULT CURRENT_DATE
);
