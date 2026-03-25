/*
    Silver Table: ERP Customer Location
    Source: datasets/source_erp/LOC_A101.csv
*/

DROP TABLE IF EXISTS silver.erp_loc_a101;

CREATE TABLE silver.erp_loc_a101 (
    cid             VARCHAR(50),
    cntry           VARCHAR(100),
    dwh_create_date DATE DEFAULT CURRENT_DATE
);
