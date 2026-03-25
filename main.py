"""
Data Warehouse ETL - Main Orchestrator
Medallion Architecture: Bronze -> Silver -> Gold
"""

import argparse
import sys
from src.bronze.load_bronze import load_bronze
from src.database.init_db import init_database
from src.silver.transform_silver import transform_silver
from src.gold.build_gold import build_gold

def run_bronze():
    """Execute Bronze layer ETL."""
    print("*" * 60)
    print("Running Bronze layer ETL...")
    print("*" * 60)
    load_bronze()

def run_silver():
    """Execute Silver layer ETL."""
    print("Running Silver layer ETL...")
    transform_silver()

def run_gold():
    """Execute Gold layer ETL."""
    print("*" * 60)
    print("Running Gold layer ETL...")
    print("*" * 60)
    build_gold()

def run_all():
    """Execute full ETL pipeline."""
    print("=" * 60)
    print("DATA WAREHOUSE ETL - FULL PIPELINE")
    print("=" * 60)

    # init_database()
    # run_bronze()
    # run_silver()
    run_gold()
    print("=" * 60)
    print("ETL Pipeline Complete!")
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description="Data Warehouse ETL Pipeline")
    parser.add_argument(
        "--layer",
        choices=["bronze", "silver", "gold", "all"],
        default="all",
        help="Which layer to run (default: all)"
    )

    args = parser.parse_args()


    if args.layer == "bronze":
        run_bronze()
    elif args.layer == "silver":
        run_silver()
    elif args.layer == "gold":
        run_gold()
    else:
        run_all()

if __name__ == "__main__":
    main()
