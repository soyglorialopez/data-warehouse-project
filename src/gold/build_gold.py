from src.utils.db_utils import get_connection


def build_gold():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE OR REPLACE VIEW gold.dim_customers AS
        SELECT
            ROW_NUMBER() OVER (ORDER BY ci.cst_id) AS customer_key,
            ci.cst_id           AS customer_id,
            ci.cst_key          AS customer_number,
            ci.cst_firstname    AS first_name,
            ci.cst_lastname     AS last_name,
            el.cntry            AS country,
            ci.cst_marital_status AS marital_status,
            CASE WHEN ci.cst_gndr != 'n/a' THEN ci.cst_gndr --CRM is the Master for gender
                 ELSE COALESCE(ea.gen, 'n/a') 
            END AS gender,
            ea.bdate            AS birthdate,
            ci.cst_create_date  AS create_date
        FROM silver.crm_cust_info ci
        LEFT JOIN silver.erp_cust_az12 ea ON ci.cst_key = ea.cid
        LEFT JOIN silver.erp_loc_a101  el ON ci.cst_key = el.cid
    """
    )
    
    
    cursor.execute("""
        CREATE OR REPLACE VIEW gold.dim_products AS
        SELECT
            ROW_NUMBER() OVER (ORDER BY p.prd_start_dt, p.prd_key) AS product_key,
            p.prd_id        AS product_id,
            p.prd_key       AS product_number,
            p.prd_nm        AS product_name,
            p.cat_id        AS category_id,
            c.cat           AS category,
            c.subcat        AS subcategory,
            c.maintenance,
            p.prd_cost      AS cost,
            p.prd_line      AS product_line,
            p.prd_start_dt  AS start_date
        FROM silver.crm_prd_info p
        LEFT JOIN silver.erp_px_cat_g1v2 c ON p.cat_id = c.id
        WHERE p.prd_end_dt IS NULL
    """)
    
    
    cursor.execute("""
        CREATE OR REPLACE VIEW gold.fact_sales AS
        SELECT
            s.sls_ord_num   AS order_number,
            pr.product_key   AS product_key,
            c.customer_key   AS customer_key,
            s.sls_order_dt  AS order_date,
            s.sls_ship_dt   AS ship_date,
            s.sls_due_dt    AS due_date,
            s.sls_sales     AS sales,
            s.sls_quantity  AS quantity,
            s.sls_price     AS price
        FROM silver.crm_sales_details s
        LEFT JOIN gold.dim_products pr 
        ON s.sls_prd_key = pr.product_number
        LEFT JOIN gold.dim_customers c
        ON s.sls_cust_id = c.customer_id
    """)

    
    conn.commit()
    print("Gold views created successfully.")