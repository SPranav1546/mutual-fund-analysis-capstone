
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
DAY 2: SQLITE DATABASE LOADER

Objectives:
1. Create bluestock_mf.db.
2. Execute schema.sql.
3. Populate dimension tables.
4. Generate dim_date.
5. Load all 10 cleaned datasets.
6. Maintain foreign key relationships.
7. Verify database row counts against CSV files.
8. Check foreign key integrity.
"""

from pathlib import Path
import sqlite3
import pandas as pd

from sqlalchemy import create_engine, event, text


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

SCHEMA_FILE = BASE_DIR / "schema.sql"
DATABASE_FILE = BASE_DIR / "bluestock_mf.db"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{DATABASE_FILE.as_posix()}"


# ============================================================
# 2. DATABASE ENGINE
# ============================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={"timeout": 30}
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):

    cursor = dbapi_connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.close()


# ============================================================
# 3. LOAD CLEANED CSV FILES
# ============================================================

def load_csv(filename):

    filepath = PROCESSED_DIR / filename

    if not filepath.exists():

        raise FileNotFoundError(
            f"Cleaned dataset not found: {filepath}"
        )

    df = pd.read_csv(filepath)

    print(
        f"Loaded {filename}: {len(df)} records"
    )

    return df


# ============================================================
# 4. EXECUTE SQL SCHEMA
# ============================================================

def create_database_schema():

    print("\n" + "=" * 70)
    print("CREATING SQLITE DATABASE SCHEMA")
    print("=" * 70)

    if not SCHEMA_FILE.exists():

        raise FileNotFoundError(
            "schema.sql not found in project root."
        )

    schema_sql = SCHEMA_FILE.read_text(
        encoding="utf-8"
    )

    # Execute the complete SQL script.
    # This also enables foreign key enforcement.
    with sqlite3.connect(DATABASE_FILE) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript(schema_sql)

    print("Schema executed successfully.")

    print("Database:", DATABASE_FILE)


# ============================================================
# 5. LOAD ALL CLEANED DATASETS
# ============================================================

def load_all_datasets():

    print("\n" + "=" * 70)
    print("LOADING CLEANED DATASETS")
    print("=" * 70)

    datasets = {

        "fund_master":
            load_csv("clean_fund_master.csv"),

        "nav_history":
            load_csv("clean_nav_history.csv"),

        "aum":
            load_csv("clean_aum_by_fund_house.csv"),

        "sip":
            load_csv("clean_monthly_sip_inflows.csv"),

        "category":
            load_csv("clean_category_inflows.csv"),

        "folios":
            load_csv("clean_industry_folio_count.csv"),

        "performance":
            load_csv("clean_scheme_performance.csv"),

        "transactions":
            load_csv("clean_investor_transactions.csv"),

        "holdings":
            load_csv("clean_portfolio_holdings.csv"),

        "benchmark":
            load_csv("clean_benchmark_indices.csv")

    }

    return datasets


# ============================================================
# 6. STANDARDISE DATA TYPES
# ============================================================

def standardise_codes(datasets):

    code_datasets = [
        "fund_master",
        "nav_history",
        "performance",
        "transactions",
        "holdings"
    ]

    for name in code_datasets:

        if "amfi_code" in datasets[name].columns:

            datasets[name]["amfi_code"] = (
                datasets[name]["amfi_code"]
                .astype("string")
                .str.strip()
            )


# ============================================================
# 7. CREATE DATE DIMENSION
# ============================================================

def create_date_dimension(datasets):

    print("\n" + "=" * 70)
    print("CREATING DATE DIMENSION")
    print("=" * 70)

    date_columns = [

        ("nav_history", "date"),

        ("transactions", "transaction_date"),

        ("aum", "date"),

        ("sip", "month"),

        ("category", "month"),

        ("folios", "month"),

        ("holdings", "portfolio_date"),

        ("benchmark", "date")

    ]

    all_dates = []

    for dataset_name, column in date_columns:

        dates = pd.to_datetime(
            datasets[dataset_name][column],
            errors="coerce"
        )

        all_dates.extend(
            dates.dropna().tolist()
        )

    # Include scheme launch dates.
    launch_dates = pd.to_datetime(
        datasets["fund_master"]["launch_date"],
        errors="coerce"
    )

    all_dates.extend(
        launch_dates.dropna().tolist()
    )

    unique_dates = sorted(
        set(pd.Timestamp(d).normalize() for d in all_dates)
    )

    dim_date = pd.DataFrame({

        "full_date": unique_dates

    })

    dim_date["date_id"] = (
        dim_date["full_date"].dt.strftime("%Y%m%d")
        .astype(int)
    )

    dim_date["year"] = (
        dim_date["full_date"].dt.year
    )

    dim_date["month"] = (
        dim_date["full_date"].dt.month
    )

    dim_date["month_name"] = (
        dim_date["full_date"].dt.month_name()
    )

    dim_date["quarter"] = (
        dim_date["full_date"].dt.quarter
    )

    dim_date["day"] = (
        dim_date["full_date"].dt.day
    )

    dim_date["day_name"] = (
        dim_date["full_date"].dt.day_name()
    )

    dim_date["is_weekday"] = (
        dim_date["full_date"].dt.weekday < 5
    ).astype(int)

    dim_date["full_date"] = (
        dim_date["full_date"].dt.strftime("%Y-%m-%d")
    )

    dim_date = dim_date[[
        "date_id",
        "full_date",
        "year",
        "month",
        "month_name",
        "quarter",
        "day",
        "day_name",
        "is_weekday"
    ]]

    dim_date.to_sql(
        "dim_date",
        engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print("Date dimension created.")
    print("Total unique dates:", len(dim_date))

    return dim_date


# ============================================================
# 8. LOAD DIMENSION TABLES
# ============================================================

def load_dimensions(datasets):

    print("\n" + "=" * 70)
    print("LOADING DIMENSION TABLES")
    print("=" * 70)

    # --------------------------------------------------------
    # DIM FUND
    # --------------------------------------------------------

    dim_fund = datasets["fund_master"].copy()

    dim_fund["amfi_code"] = (
        dim_fund["amfi_code"].astype(str)
    )

    dim_fund.to_sql(
        "dim_fund",
        engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print("dim_fund loaded:", len(dim_fund))

    # --------------------------------------------------------
    # DIM FUND HOUSE
    # --------------------------------------------------------

    dim_fund_house = pd.DataFrame({

        "fund_house": sorted(
            datasets["fund_master"]["fund_house"]
            .dropna()
            .unique()
        )

    })

    dim_fund_house.to_sql(
        "dim_fund_house",
        engine,
        if_exists="append",
        index=False
    )

    print(
        "dim_fund_house loaded:",
        len(dim_fund_house)
    )


# ============================================================
# 9. LOAD FACT NAV
# ============================================================

def load_fact_nav(datasets):

    print("\nLoading fact_nav...")

    df = datasets["nav_history"].copy()

    df = df.rename(
        columns={"date": "nav_date"}
    )

    df["nav_date"] = pd.to_datetime(
        df["nav_date"]
    ).dt.strftime("%Y-%m-%d")

    df.to_sql(
        "fact_nav",
        engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print("fact_nav loaded:", len(df))


# ============================================================
# 10. LOAD FACT TRANSACTIONS
# ============================================================

def load_fact_transactions(datasets):

    print("\nLoading fact_transactions...")

    df = datasets["transactions"].copy()

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    ).dt.strftime("%Y-%m-%d")

    df.to_sql(
        "fact_transactions",
        engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print("fact_transactions loaded:", len(df))


# ============================================================
# 11. LOAD FACT PERFORMANCE
# ============================================================

def load_fact_performance(datasets):

    print("\nLoading fact_performance...")

    df = datasets["performance"].copy()

    df.to_sql(
        "fact_performance",
        engine,
        if_exists="append",
        index=False
    )

    print("fact_performance loaded:", len(df))


# ============================================================
# 12. LOAD FACT AUM
# ============================================================

def load_fact_aum(datasets):

    print("\nLoading fact_aum...")

    df = datasets["aum"].copy()

    df["aum_date"] = pd.to_datetime(
        df["date"]
    ).dt.strftime("%Y-%m-%d")

    df = df.drop(
        columns=["date"]
    )

    df.to_sql(
        "fact_aum",
        engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print("fact_aum loaded:", len(df))


# ============================================================
# 13. LOAD SUPPORTING FACT TABLES
# ============================================================

def load_supporting_tables(datasets):

    print("\n" + "=" * 70)
    print("LOADING SUPPORTING TABLES")
    print("=" * 70)

    # SIP INDUSTRY
    sip = datasets["sip"].copy()

    sip["month"] = pd.to_datetime(
        sip["month"]
    ).dt.strftime("%Y-%m-%d")

    sip.to_sql(
        "fact_sip_industry",
        engine,
        if_exists="append",
        index=False
    )

    print("fact_sip_industry loaded:", len(sip))

    # CATEGORY INFLOWS
    category = datasets["category"].copy()

    category["month"] = pd.to_datetime(
        category["month"]
    ).dt.strftime("%Y-%m-%d")

    category.to_sql(
        "fact_category_inflows",
        engine,
        if_exists="append",
        index=False
    )

    print("fact_category_inflows loaded:", len(category))

    # INDUSTRY FOLIOS
    folios = datasets["folios"].copy()

    folios["month"] = pd.to_datetime(
        folios["month"]
    ).dt.strftime("%Y-%m-%d")

    folios.to_sql(
        "fact_industry_folios",
        engine,
        if_exists="append",
        index=False
    )

    print("fact_industry_folios loaded:", len(folios))

    # PORTFOLIO HOLDINGS
    holdings = datasets["holdings"].copy()

    holdings["portfolio_date"] = pd.to_datetime(
        holdings["portfolio_date"]
    ).dt.strftime("%Y-%m-%d")

    holdings.to_sql(
        "fact_portfolio_holdings",
        engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print(
        "fact_portfolio_holdings loaded:",
        len(holdings)
    )

    # BENCHMARK INDICES
    benchmark = datasets["benchmark"].copy()

    benchmark["benchmark_date"] = pd.to_datetime(
        benchmark["date"]
    ).dt.strftime("%Y-%m-%d")

    benchmark = benchmark.drop(
        columns=["date"]
    )

    benchmark.to_sql(
        "fact_benchmark_indices",
        engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print(
        "fact_benchmark_indices loaded:",
        len(benchmark)
    )


# ============================================================
# 14. VERIFY DATABASE ROW COUNTS
# ============================================================

def verify_row_counts(datasets):

    print("\n" + "=" * 70)
    print("DATABASE ROW COUNT VERIFICATION")
    print("=" * 70)

    verification = {

        "dim_fund": len(datasets["fund_master"]),

        "fact_nav": len(datasets["nav_history"]),

        "fact_transactions": len(datasets["transactions"]),

        "fact_performance": len(datasets["performance"]),

        "fact_aum": len(datasets["aum"]),

        "fact_sip_industry": len(datasets["sip"]),

        "fact_category_inflows": len(datasets["category"]),

        "fact_industry_folios": len(datasets["folios"]),

        "fact_portfolio_holdings": len(datasets["holdings"]),

        "fact_benchmark_indices": len(datasets["benchmark"])

    }

    results = []

    with engine.connect() as connection:

        for table, expected in verification.items():

            actual = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            status = (
                "PASS" if actual == expected
                else "FAIL"
            )

            results.append({

                "table_name": table,

                "source_rows": expected,

                "database_rows": actual,

                "status": status

            })

            print(
                f"{table:<30} "
                f"Source: {expected:<10} "
                f"Database: {actual:<10} "
                f"{status}"
            )

    result_df = pd.DataFrame(results)

    result_df.to_csv(
        REPORT_DIR / "day2_database_verification.csv",
        index=False
    )

    if not (result_df["status"] == "PASS").all():

        raise RuntimeError(
            "Database row count verification failed."
        )

    print("\nAll row counts match successfully.")

    return result_df


# ============================================================
# 15. FOREIGN KEY VALIDATION
# ============================================================

def verify_foreign_keys():

    print("\n" + "=" * 70)
    print("FOREIGN KEY VALIDATION")
    print("=" * 70)

    with engine.connect() as connection:

        result = connection.execute(
            text("PRAGMA foreign_key_check")
        ).fetchall()

    if result:

        print("Foreign key violations found:")

        for row in result:
            print(row)

        raise RuntimeError(
            "Foreign key validation failed."
        )

    print("No foreign key violations found.")


# ============================================================
# 16. DISPLAY DATABASE TABLES
# ============================================================

def display_database_tables():

    print("\n" + "=" * 70)
    print("DATABASE TABLE SUMMARY")
    print("=" * 70)

    with engine.connect() as connection:

        tables = connection.execute(
            text("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                ORDER BY name
            """)
        ).fetchall()

    for table in tables:

        print("-", table[0])

    print("\nTotal tables:", len(tables))


# ============================================================
# 17. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    try:

        print("=" * 70)
        print("BLUESTOCK MUTUAL FUND ANALYTICS")
        print("DAY 2 - SQLITE DATABASE LOADING")
        print("=" * 70)

        # Create schema
        create_database_schema()

        # Read datasets
        datasets = load_all_datasets()

        # Standardise codes
        standardise_codes(datasets)

        # Populate dimensions
        create_date_dimension(datasets)

        load_dimensions(datasets)

        # Load core fact tables
        load_fact_nav(datasets)

        load_fact_transactions(datasets)

        load_fact_performance(datasets)

        load_fact_aum(datasets)

        # Load supporting tables
        load_supporting_tables(datasets)

        # Verify all records
        verify_row_counts(datasets)

        # Verify relationships
        verify_foreign_keys()

        # Display tables
        display_database_tables()

        print("\n" + "=" * 70)
        print("DATABASE LOADING COMPLETED SUCCESSFULLY")
        print("=" * 70)

        print("\nDatabase location:")
        print(DATABASE_FILE)

    except Exception as error:

        print("\n" + "=" * 70)
        print("DATABASE LOADING FAILED")
        print("=" * 70)

        print("Error:", error)

        raise

    finally:

        engine.dispose()
