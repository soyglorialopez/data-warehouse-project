import psycopg2
import pandas as pd
from pathlib import Path
from src.config.settings import get_connection_params, SQL_PATH

def get_connection():
    """Create and return a psycopg2 connection to PostgreSQL."""
    return psycopg2.connect(**get_connection_params())

def execute_query(query: str, params: tuple = None) -> None:
    """Execute a SQL query (INSERT, UPDATE, DELETE, DDL)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()

def execute_query_fetch(query: str, params: tuple = None) -> list:
    """Execute a SQL query and return results as list of tuples."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.fetchall()

def execute_query_df(query: str, params: tuple = None) -> pd.DataFrame:
    """Execute a SQL query and return results as pandas DataFrame."""
    with get_connection() as conn:
        if params:
            return pd.read_sql(query, conn, params=params)
        return pd.read_sql(query, conn)

def execute_sql_file(file_path: str) -> None:
    """Execute a SQL file."""
    path = Path(file_path)
    if not path.is_absolute():
        path = SQL_PATH / file_path

    with open(path, "r") as f:
        sql_content = f.read()

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql_content)
        conn.commit()

def bulk_insert_df(df: pd.DataFrame, table_name: str, schema: str = "public") -> None:
    """Bulk insert a pandas DataFrame into a PostgreSQL table."""
    full_table_name = f"{schema}.{table_name}"

    columns = ", ".join(df.columns)
    placeholders = ", ".join(["%s" for _ in df.columns])
    insert_sql = f"INSERT INTO {full_table_name} ({columns}) VALUES ({placeholders})"

    with get_connection() as conn:
        cursor = conn.cursor()
        data = [tuple(row) for row in df.itertuples(index=False, name=None)]
        cursor.executemany(insert_sql, data)
        conn.commit()

def truncate_table(table_name: str, schema: str = "public") -> None:
    """Truncate a table."""
    execute_query(f"TRUNCATE TABLE {schema}.{table_name}")

def table_exists(table_name: str, schema: str = "public") -> bool:
    """Check if a table exists in the database."""
    query = """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = %s AND table_name = %s
    """
    result = execute_query_fetch(query, (schema, table_name))
    return result[0][0] > 0
