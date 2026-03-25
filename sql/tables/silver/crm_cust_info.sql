/*
    Silver Table: CRM Customer Information
    Source: datasets/source_crm/cust_info.csv
*/

DROP TABLE IF EXISTS silver.crm_cust_info;

CREATE TABLE silver.crm_cust_info (
    cst_id              INTEGER,
    cst_key             VARCHAR(50),
    cst_firstname       VARCHAR(100),
    cst_lastname        VARCHAR(100),
    cst_marital_status  VARCHAR(10),
    cst_gndr            VARCHAR(10),
    cst_create_date     DATE,
    dwh_create_date     DATE DEFAULT CURRENT_DATE
);
