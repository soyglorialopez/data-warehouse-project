/*
    Bronze Table: CRM Product Information
    Source: datasets/source_crm/prd_info.csv
*/

DROP TABLE IF EXISTS bronze.crm_prd_info;

CREATE TABLE bronze.crm_prd_info (
    prd_id          INTEGER,
    prd_key         VARCHAR(50),
    prd_nm          VARCHAR(200),
    prd_cost        NUMERIC(18,2),
    prd_line        VARCHAR(10),
    prd_start_dt    DATE,
    prd_end_dt      DATE
);
