/*
    Silver Table: ERP Product Categories
    Source: datasets/source_erp/PX_CAT_G1V2.csv
*/

DROP TABLE IF EXISTS silver.erp_px_cat_g1v2;

CREATE TABLE silver.erp_px_cat_g1v2 (
    id              VARCHAR(50),
    cat             VARCHAR(100),
    subcat          VARCHAR(100),
    maintenance     VARCHAR(10),
    dwh_create_date DATE DEFAULT CURRENT_DATE
);
