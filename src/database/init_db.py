from src.utils.db_utils import execute_sql_file


def init_database():
    """Initialize the database by creating necessary schemas and tables."""
    try:
        print("Creating bronze, silver, and gold schemas...")
        execute_sql_file("schemas/create_bronze_schema.sql")
        execute_sql_file("schemas/create_silver_schema.sql")
        execute_sql_file("schemas/create_gold_schema.sql")

        print("Creating tables in bronze schema...")
        execute_sql_file("tables/bronze/crm_cust_info.sql")
        execute_sql_file("tables/bronze/crm_sales_details.sql")
        execute_sql_file("tables/bronze/crm_prd_info.sql")
        execute_sql_file("tables/bronze/erp_cust_az12.sql")
        execute_sql_file("tables/bronze/erp_loc_a101.sql")
        execute_sql_file("tables/bronze/erp_px_cat_g1v2.sql")

        print("Creating tables in silver schema...")
        execute_sql_file("tables/silver/crm_cust_info.sql")
        execute_sql_file("tables/silver/crm_sales_details.sql")
        execute_sql_file("tables/silver/crm_prd_info.sql")
        execute_sql_file("tables/silver/erp_cust_az12.sql")
        execute_sql_file("tables/silver/erp_loc_a101.sql")
        execute_sql_file("tables/silver/erp_px_cat_g1v2.sql")
        

        print("Database initialization complete!")
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise
