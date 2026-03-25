/*
    Bronze Table: CRM Sales Details
    Source: datasets/source_crm/sales_details.csv
*/

DROP TABLE IF EXISTS bronze.crm_sales_details;

CREATE TABLE bronze.crm_sales_details (
    sls_ord_num     VARCHAR(50),
    sls_prd_key     VARCHAR(50),
    sls_cust_id     INTEGER,
    sls_order_dt    INTEGER,  -- Raw format from source (YYYYMMDD as integer)
    sls_ship_dt     INTEGER,
    sls_due_dt      INTEGER,
    sls_sales       NUMERIC(18,2),
    sls_quantity    INTEGER,
    sls_price       NUMERIC(18,2)
);
