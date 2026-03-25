import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATASETS_PATH = PROJECT_ROOT / "datasets"
SQL_PATH = PROJECT_ROOT / "sql"
LOGS_PATH = PROJECT_ROOT / "logs"

# Data source paths
SOURCE_CRM_PATH = DATASETS_PATH / "source_crm"
SOURCE_ERP_PATH = DATASETS_PATH / "source_erp"

# PostgreSQL connection settings
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = os.getenv("PG_PORT", "5432")
PG_DATABASE = os.getenv("PG_DATABASE", "DataWarehouse")
PG_USERNAME = os.getenv("PG_USERNAME", "postgres")
PG_PASSWORD = os.getenv("PG_PASSWORD", "")

def get_connection_params():
    """Return PostgreSQL connection parameters as a dictionary."""
    return {
        "host": PG_HOST,
        "port": PG_PORT,
        "database": PG_DATABASE,
        "user": PG_USERNAME,
        "password": PG_PASSWORD,
    }
