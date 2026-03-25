/*
    Bronze Table: ERP Customer Demographics
    Source: datasets/source_erp/CUST_AZ12.csv
*/

DROP TABLE IF EXISTS bronze.erp_cust_az12;

CREATE TABLE bronze.erp_cust_az12 (
    cid             VARCHAR(50),
    bdate           DATE,
    gen             VARCHAR(20)
);
