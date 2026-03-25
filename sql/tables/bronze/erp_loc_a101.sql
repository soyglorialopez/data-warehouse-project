/*
    Bronze Table: ERP Customer Location
    Source: datasets/source_erp/LOC_A101.csv
*/

DROP TABLE IF EXISTS bronze.erp_loc_a101;

CREATE TABLE bronze.erp_loc_a101 (
    cid             VARCHAR(50),
    cntry           VARCHAR(100)
);
