
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 1: Data Ingestion

Purpose:
Load all 10 provided CSV datasets using Pandas.
Display shape, data types, first five records,
missing values and duplicate records.
"""

from pathlib import Path
import pandas as pd

# ------------------------------------------------
# 1. Define project paths
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

# ------------------------------------------------
# 2. Define the 10 datasets
# ------------------------------------------------

DATASETS = {
    "Fund Master": "01_fund_master.csv",
    "NAV History": "02_nav_history.csv",
    "AUM by Fund House": "03_aum_by_fund_house.csv",
    "Monthly SIP Inflows": "04_monthly_sip_inflows.csv",
    "Category Inflows": "05_category_inflows.csv",
    "Industry Folio Count": "06_industry_folio_count.csv",
    "Scheme Performance": "07_scheme_performance.csv",
    "Investor Transactions": "08_investor_transactions.csv",
    "Portfolio Holdings": "09_portfolio_holdings.csv",
    "Benchmark Indices": "10_benchmark_indices.csv"
}

# ------------------------------------------------
# 3. Check raw data folder
# ------------------------------------------------

if not RAW_DIR.exists():
    raise FileNotFoundError(
        f"Raw data folder not found: {RAW_DIR}"
    )

print("=" * 75)
print("BLUESTOCK MUTUAL FUND ANALYTICS - DATA INGESTION")
print("=" * 75)

# ------------------------------------------------
# 4. Load and inspect each dataset
# ------------------------------------------------

loaded_datasets = {}

for dataset_name, filename in DATASETS.items():

    # Find CSV using its suffix because original
    # filenames may contain timestamp prefixes.
    matching_files = list(RAW_DIR.glob(f"*{filename}"))

    if not matching_files:
        print(f"\nWARNING: {filename} not found.")
        continue

    file_path = matching_files[0]

    try:
        df = pd.read_csv(file_path)

        loaded_datasets[dataset_name] = df

        print("\n" + "=" * 75)
        print(f"DATASET: {dataset_name}")
        print(f"FILE: {file_path.name}")
        print("=" * 75)

        # Dataset dimensions
        print("\n1. SHAPE:")
        print(df.shape)

        # Column data types
        print("\n2. DATA TYPES:")
        print(df.dtypes)

        # First five records
        print("\n3. FIRST FIVE RECORDS:")
        print(df.head())

        # Missing value inspection
        print("\n4. MISSING VALUES:")
        print(df.isnull().sum())

        # Duplicate record inspection
        print("\n5. DUPLICATE ROWS:")
        print(df.duplicated().sum())

    except Exception as error:
        print(f"ERROR loading {filename}: {error}")

# ------------------------------------------------
# 5. Final ingestion summary
# ------------------------------------------------

print("\n" + "=" * 75)
print("FINAL INGESTION SUMMARY")
print("=" * 75)

print(f"Expected datasets : {len(DATASETS)}")
print(f"Successfully loaded: {len(loaded_datasets)}")

for name, df in loaded_datasets.items():
    print(f"{name:<30} {df.shape}")

print("\nDATA INGESTION COMPLETED.")
