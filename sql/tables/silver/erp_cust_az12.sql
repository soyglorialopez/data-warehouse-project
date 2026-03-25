/*
    Silver Table: ERP Customer Demographics
    Source: datasets/source_erp/CUST_AZ12.csv
*/

DROP TABLE IF EXISTS silver.erp_cust_az12;

CREATE TABLE silver.erp_cust_az12 (
    cid             VARCHAR(50),
    bdate           DATE,
    gen             VARCHAR(20),
    dwh_create_date DATE DEFAULT CURRENT_DATE
);
