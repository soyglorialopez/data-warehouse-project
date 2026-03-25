/*
    Silver Table: CRM Product Information
    Source: datasets/source_crm/prd_info.csv
*/

DROP TABLE IF EXISTS silver.crm_prd_info;

CREATE TABLE silver.crm_prd_info (
    prd_id          INTEGER,
    cat_id        VARCHAR(50),
    prd_key         VARCHAR(50),
    prd_nm          VARCHAR(200),
    prd_cost        NUMERIC,
    prd_line        VARCHAR(50),
    prd_start_dt    DATE,
    prd_end_dt      DATE,
    dwh_create_date DATE DEFAULT CURRENT_DATE
);
