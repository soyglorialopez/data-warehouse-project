from src.utils.db_utils import *
import pandas as pd

# Bronze Layer ETL
# TODO: Implement data ingestion from CSV sources to Bronze tables
def load_bronze():
    get_connection()

    total_start_time = pd.Timestamp.now()

    print("-" * 60)
    print("Loading CRM Tables")
    print("-" * 60)

    start_time = pd.Timestamp.now()
    print('>> Truncating bronze.crm_cust_info table')
    if (table_exists("cust_info")):
        truncate_table("cust_info")

    print('>> Inserting data into bronze.crm_cust_info table')
    df = pd.read_csv("datasets/source_crm/cust_info.csv")
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "crm_cust_info", schema="bronze")

    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")


    start_time = pd.Timestamp.now()
    print('>> Truncating bronze.crm_sales_details table')
    if (table_exists("sales_details")):
        truncate_table("sales_details")

    print('>> Inserting data into bronze.crm_sales_details table')
    df = pd.read_csv("datasets/source_crm/sales_details.csv")
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "crm_sales_details", schema="bronze")
    
    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")
    
    
    start_time = pd.Timestamp.now()
    print(">> Truncating bronze.crm_prd_info table")
    if (table_exists("prd_info")):
        truncate_table("prd_info")

    print('>> Inserting data into bronze.crm_prd_info table')
    df = pd.read_csv("datasets/source_crm/prd_info.csv")
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "crm_prd_info", schema="bronze")
    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")
    
    
    print("-" * 60)
    print("Loading ERP Tables")
    print("-" * 60)

    start_time = pd.Timestamp.now()
    print('>> Truncating bronze.erp_cust_az12 table')
    if (table_exists("cust_az12")):
        truncate_table("cust_az12")         
    
    print('>> Inserting data into bronze.erp_cust_az12 table')
    df = pd.read_csv("datasets/source_erp/CUST_AZ12.csv")       
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "erp_cust_az12", schema="bronze")
    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")
    
    
    start_time = pd.Timestamp.now()
    print('>> Truncating bronze.erp_loc_a101 table')
    if (table_exists("loc_a101")):
        truncate_table("loc_a101")
    
    print('>> Inserting data into bronze.erp_loc_a101 table')
    df = pd.read_csv("datasets/source_erp/LOC_A101.csv")       
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "erp_loc_a101", schema="bronze")
    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")
    
    start_time = pd.Timestamp.now()
    print('>> Truncating bronze.erp_px_cat_g1v2 table')
    if (table_exists("px_cat_g1v2")):
        truncate_table("px_cat_g1v2")
        
    print('>> Inserting data into bronze.erp_px_cat_g1v2 table')
    df = pd.read_csv("datasets/source_erp/PX_CAT_G1V2.csv")
    df = df.replace({float('nan'): None})
    bulk_insert_df(df, "erp_px_cat_g1v2", schema="bronze")
    duration = pd.Timestamp.now() - start_time
    print(f"   >> Load Duration: {duration.total_seconds():.2f} seconds")

    print("-" * 60)
    total_duration = pd.Timestamp.now() - total_start_time
    print(f"Bronze Layer Load Complete - Total Duration: {total_duration.total_seconds():.2f} seconds")
    print("-" * 60)