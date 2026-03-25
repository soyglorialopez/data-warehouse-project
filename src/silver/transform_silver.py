from src.utils.db_utils import *
import pandas as pd


def clean_date(col):
    col = col.astype(str).str.strip()
    col = col.where((col != "0") & (col.str.len() == 8), None)
    return pd.to_datetime(col, format="%Y%m%d", errors="coerce")


def crm_cust_info():
    print('>> Truncating silver.crm_cust_info table')
    if (table_exists("crm_cust_info")):
            truncate_table("crm_cust_info")
            
    df = execute_query_df("SELECT * FROM bronze.crm_cust_info")
    # Check for Nulls or Duplicates in Primary Keys
    df = (
        df.sort_values("cst_create_date", ascending=False)
        .drop_duplicates(subset="cst_id", keep="first")
        .reset_index(drop=True)
        .dropna(subset=["cst_id"])
    )

    # Check for unwanted spaces in string values
    df["cst_firstname"] = df["cst_firstname"].str.strip()
    df["cst_lastname"] = df["cst_lastname"].str.strip()

    # Check the consistency of values in low cardinality columns
    df["cst_marital_status"] = (
        df["cst_marital_status"].replace({"S": "Single", "M": "Married"}).fillna("n/a")
    )
    df["cst_gndr"] = df["cst_gndr"].replace({"M": "Male", "F": "Female"}).fillna("n/a")

    print('>> Inserting data into silver.crm_cust_info table')
    bulk_insert_df(df, "crm_cust_info", schema="silver")


def crm_prd_info():
    print('>> Truncating silver.crm_prd_info table')
    if (table_exists("crm_prd_info")):
            truncate_table("crm_prd_info")

    df = execute_query_df("SELECT * FROM bronze.crm_prd_info")

    df["cat_id"] = df["prd_key"].str[0:5].str.replace("-", "_")
    df["prd_key"] = df["prd_key"].str[6:]

    df["prd_cost"].fillna(0)
    df["prd_line"] = (
        df["prd_line"]
        .str.strip()
        .replace({"R": "Road", "M": "Mountain", "S": "Other Sales", "T": "Touring"})
        .fillna("n/a")
    )
    df = df.sort_values("prd_start_dt")
    df["prd_end_dt"] = df.groupby("prd_key")["prd_start_dt"].shift(-1) - pd.Timedelta(
        days=1
    )
    df = df.where(df.notna(), None)

    print(df)
    print("holaa")
    print('>> Inserting data into silver.crm_prd_info table')
    bulk_insert_df(df, "crm_prd_info", schema="silver")


def crm_sales_details():
    print('>> Truncating silver.crm_sales_details table')
    if (table_exists("crm_sales_details")):
        truncate_table("crm_sales_details")

    df = execute_query_df("SELECT * FROM bronze.crm_sales_details")
    # print(df)
    df["sls_order_dt"] = clean_date(df["sls_order_dt"])
    df["sls_ship_dt"] = clean_date(df["sls_ship_dt"])
    df["sls_due_dt"] = clean_date(df["sls_due_dt"])

    for col in ["sls_order_dt", "sls_ship_dt", "sls_due_dt"]:
        df[col] = df[col].astype(object).where(df[col].notna(), other=None)

    calculated = df["sls_quantity"] * df["sls_price"].abs() 
    mask = df["sls_sales"].isna() | (df["sls_sales"] <= 0) | (df["sls_sales"] != calculated)
    df["sls_sales"] = df["sls_sales"].where(~mask, calculated)
    df = df.where(df.notna(), None)

    print(df[df["sls_prd_key"] == "SO64338"])
    print('>> Inserting data into silver.crm_sales_details table')
    bulk_insert_df(df, "crm_sales_details", schema="silver")

def erp_cust_az12():
    print('>> Truncating silver.erp_cust_az12 table')
    if (table_exists("erp_cust_az12")):
            truncate_table("erp_cust_az12")

    df = execute_query_df("SELECT * FROM bronze.erp_cust_az12")
    df["cid"] = df["cid"].str[4:].where(df["cid"].str.startswith("NAS"), df["cid"])
    from datetime import date
    df["bdate"] = df["bdate"].where(df["bdate"] <= date.today(), None)

    df["gen"] = df["gen"].replace({"M": "Male", "F": "Female"}).fillna("n/a")
    print('>> Inserting data into silver.erp_cust_az12 table')
    bulk_insert_df(df, "erp_cust_az12", schema="silver")


def erp_loc_a101():
    print('>> Truncating silver.erp_loc_a101 table')
    if (table_exists("erp_loc_a101")):
            truncate_table("erp_loc_a101")

    df = execute_query_df("SELECT * FROM bronze.erp_loc_a101")
    df['cid'] = df['cid'].str.replace("-", "")
    df["cntry"] = df["cntry"].replace(
        {
            "DE": "Germany",
            "US": "UNITED STATED",
            "USA": "UNITED STATED",
            'NULL': 'n/a',
            '': 'n/a'
            
        }
    )
    print('>> Inserting data into silver.erp_loc_a101 table')
    bulk_insert_df(df, "erp_loc_a101", schema="silver")


def erp_px_cat_g1v2():
    print('>> Truncating silver.erp_px_cat_g1v2 table')
    if (table_exists("erp_px_cat_g1v2")):
            truncate_table("erp_px_cat_g1v2")

    df = execute_query_df("SELECT * FROM bronze.erp_px_cat_g1v2")
    df["id"] = df["id"].str[4:].where(df["id"].str.startswith("CAT_"), df["id"])
    df["cat"] = df["cat"].str.strip()
    df["subcat"] = df["subcat"].str.strip()
    print('>> Inserting data into silver.erp_px_cat_g1v2 table')
    bulk_insert_df(df, "erp_px_cat_g1v2", schema="silver")


def transform_silver():
    print("HOLAA")
    # get_connection()

    # crm_cust_info()
    # crm_prd_info()
    crm_sales_details()
    # erp_cust_az12()
    # erp_loc_a101()
    # erp_px_cat_g1v2()
