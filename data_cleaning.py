
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
DAY 2: DATA CLEANING AND PREPROCESSING

Objectives:
1. Clean all 10 original CSV datasets.
2. Standardise dates, text and numeric columns.
3. Remove duplicate records.
4. Validate NAV, transactions and performance metrics.
5. Preserve original raw datasets.
6. Save cleaned CSVs in data/processed/.
7. Generate a data quality report.
"""

from pathlib import Path
import pandas as pd
import numpy as np


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

cleaning_summary = []


# ============================================================
# 2. COMMON CLEANING FUNCTIONS
# ============================================================

def locate_file(pattern):

    files = list(RAW_DIR.glob(pattern))

    if not files:
        raise FileNotFoundError(
            f"Required file not found: {pattern}"
        )

    if len(files) > 1:
        raise ValueError(
            f"Multiple files match {pattern}: {files}"
        )

    return files[0]


def clean_text_columns(df):

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

        df[column] = df[column].replace(
            {"": pd.NA, "nan": pd.NA}
        )

    return df


def parse_date_column(df, column, dayfirst=False):

    df[column] = pd.to_datetime(
        df[column],
        errors="coerce",
        dayfirst=dayfirst
    )

    return df


def convert_numeric_columns(df, columns):

    for column in columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


def save_cleaned_dataset(
    df,
    dataset_name,
    original_rows,
    removed_duplicates=0,
    notes="No major issues detected"
):

    output_file = (
        PROCESSED_DIR / f"clean_{dataset_name}.csv"
    )

    df.to_csv(
        output_file,
        index=False,
        date_format="%Y-%m-%d"
    )

    cleaning_summary.append({

        "dataset": dataset_name,

        "original_rows": original_rows,

        "cleaned_rows": len(df),

        "duplicates_removed": removed_duplicates,

        "missing_values": int(
            df.isna().sum().sum()
        ),

        "observations": notes

    })

    print("\nDataset:", dataset_name)
    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))
    print("Duplicates removed:", removed_duplicates)
    print("Missing values:", df.isna().sum().sum())
    print("Saved:", output_file)


def remove_exact_duplicates(df):

    before = len(df)

    df = df.drop_duplicates().copy()

    removed = before - len(df)

    return df, removed


# ============================================================
# 3. CLEAN FUND MASTER
# ============================================================

def clean_fund_master():

    print("\n" + "=" * 70)
    print("CLEANING FUND MASTER")
    print("=" * 70)

    file = locate_file("*01_fund_master.csv")

    df = pd.read_csv(file, dtype={"amfi_code": "string"})

    original_rows = len(df)

    df = clean_text_columns(df)

    df["amfi_code"] = df["amfi_code"].str.strip()

    df = parse_date_column(df, "launch_date")

    numeric_columns = [
        "expense_ratio_pct",
        "exit_load_pct",
        "min_sip_amount",
        "min_lumpsum_amount"
    ]

    df = convert_numeric_columns(
        df, numeric_columns
    )

    df, duplicates = remove_exact_duplicates(df)

    # AMFI codes should be unique in Fund Master.
    duplicate_codes = df["amfi_code"].duplicated().sum()

    if duplicate_codes:
        raise ValueError(
            f"Fund Master contains {duplicate_codes} "
            "duplicate AMFI codes."
        )

    save_cleaned_dataset(
        df,
        "fund_master",
        original_rows,
        duplicates
    )


# ============================================================
# 4. CLEAN NAV HISTORY
# ============================================================

def clean_nav_history():

    print("\n" + "=" * 70)
    print("CLEANING NAV HISTORY")
    print("=" * 70)

    file = locate_file("*02_nav_history.csv")

    df = pd.read_csv(
        file,
        dtype={"amfi_code": "string"}
    )

    original_rows = len(df)

    df = clean_text_columns(df)

    df["amfi_code"] = df["amfi_code"].str.strip()

    df = parse_date_column(df, "date")

    df = convert_numeric_columns(
        df, ["nav"]
    )

    # Remove invalid scheme codes and dates.
    df = df.dropna(
        subset=["amfi_code", "date"]
    ).copy()

    # Sort before forward filling.
    df = df.sort_values(
        ["amfi_code", "date"]
    ).copy()

    # Forward-fill missing NAV within each scheme.
    df["nav"] = (
        df.groupby("amfi_code")["nav"]
        .ffill()
    )

    # Remove records with no valid NAV.
    df = df.dropna(subset=["nav"]).copy()

    # NAV must always be positive.
    df = df[df["nav"] > 0].copy()

    # Remove duplicate scheme-date combinations.
    df = df.drop_duplicates(
        subset=["amfi_code", "date"],
        keep="last"
    ).copy()

    df = df.sort_values(
        ["amfi_code", "date"]
    ).reset_index(drop=True)

    save_cleaned_dataset(
        df,
        "nav_history",
        original_rows,
        notes=(
            "Dates parsed, scheme-date duplicates removed, "
            "NAV forward-filled within existing records, "
            "non-positive NAV values excluded. "
            "No artificial weekend records created."
        )
    )


# ============================================================
# 5. CLEAN AUM BY FUND HOUSE
# ============================================================

def clean_aum():

    print("\n" + "=" * 70)
    print("CLEANING AUM BY FUND HOUSE")
    print("=" * 70)

    file = locate_file("*03_aum_by_fund_house.csv")

    df = pd.read_csv(file)

    original_rows = len(df)

    df = clean_text_columns(df)

    df = parse_date_column(df, "date")

    df = convert_numeric_columns(
        df,
        [
            "aum_lakh_crore",
            "aum_crore",
            "num_schemes"
        ]
    )

    df = df.dropna(
        subset=["date", "fund_house"]
    ).copy()

    df = df[
        (df["aum_crore"] >= 0)
        & (df["num_schemes"] >= 0)
    ].copy()

    df, duplicates = remove_exact_duplicates(df)

    df = df.sort_values(
        ["fund_house", "date"]
    )

    save_cleaned_dataset(
        df,
        "aum_by_fund_house",
        original_rows,
        duplicates
    )


# ============================================================
# 6. CLEAN MONTHLY SIP INFLOWS
# ============================================================

def clean_sip():

    print("\n" + "=" * 70)
    print("CLEANING MONTHLY SIP INFLOWS")
    print("=" * 70)

    file = locate_file("*04_monthly_sip_inflows.csv")

    df = pd.read_csv(file)

    original_rows = len(df)

    df = clean_text_columns(df)

    # Convert YYYY-MM into a proper month-start date.
    df["month"] = pd.to_datetime(
        df["month"] + "-01",
        format="%Y-%m-%d",
        errors="coerce"
    )

    numeric_columns = [
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ]

    df = convert_numeric_columns(
        df, numeric_columns
    )

    df = df.dropna(
        subset=["month"]
    ).copy()

    df, duplicates = remove_exact_duplicates(df)

    # Retain legitimate missing initial-year YoY values.
    df = df.sort_values("month")

    save_cleaned_dataset(
        df,
        "monthly_sip_inflows",
        original_rows,
        duplicates,
        notes=(
            "Month converted to datetime. "
            "Initial 12 missing YoY values retained "
            "because prior-year comparisons are unavailable."
        )
    )


# ============================================================
# 7. CLEAN CATEGORY INFLOWS
# ============================================================

def clean_category_inflows():

    print("\n" + "=" * 70)
    print("CLEANING CATEGORY INFLOWS")
    print("=" * 70)

    file = locate_file("*05_category_inflows.csv")

    df = pd.read_csv(file)

    original_rows = len(df)

    df = clean_text_columns(df)

    df["month"] = pd.to_datetime(
        df["month"] + "-01",
        format="%Y-%m-%d",
        errors="coerce"
    )

    df = convert_numeric_columns(
        df, ["net_inflow_crore"]
    )

    df = df.dropna(
        subset=["month", "category"]
    ).copy()

    df, duplicates = remove_exact_duplicates(df)

    df = df.sort_values(
        ["month", "category"]
    )

    save_cleaned_dataset(
        df,
        "category_inflows",
        original_rows,
        duplicates
    )


# ============================================================
# 8. CLEAN INDUSTRY FOLIO COUNT
# ============================================================

def clean_folio_count():

    print("\n" + "=" * 70)
    print("CLEANING INDUSTRY FOLIO COUNT")
    print("=" * 70)

    file = locate_file("*06_industry_folio_count.csv")

    df = pd.read_csv(file)

    original_rows = len(df)

    df = clean_text_columns(df)

    df["month"] = pd.to_datetime(
        df["month"] + "-01",
        format="%Y-%m-%d",
        errors="coerce"
    )

    numeric_columns = [
        "total_folios_crore",
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore"
    ]

    df = convert_numeric_columns(
        df, numeric_columns
    )

    df = df.dropna(
        subset=["month"]
    ).copy()

    df, duplicates = remove_exact_duplicates(df)

    df = df.sort_values("month")

    save_cleaned_dataset(
        df,
        "industry_folio_count",
        original_rows,
        duplicates
    )


# ============================================================
# 9. CLEAN SCHEME PERFORMANCE
# ============================================================

def clean_scheme_performance():

    print("\n" + "=" * 70)
    print("CLEANING SCHEME PERFORMANCE")
    print("=" * 70)

    file = locate_file("*07_scheme_performance.csv")

    df = pd.read_csv(
        file,
        dtype={"amfi_code": "string"}
    )

    original_rows = len(df)

    df = clean_text_columns(df)

    df["amfi_code"] = df["amfi_code"].str.strip()

    numeric_columns = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating"
    ]

    df = convert_numeric_columns(
        df, numeric_columns
    )

    # Identify unusual expense ratios.
    expense_anomalies = df[
        (df["expense_ratio_pct"] < 0.1)
        | (df["expense_ratio_pct"] > 2.5)
    ]

    # Flag negative Sharpe ratios.
    negative_sharpe = df[
        df["sharpe_ratio"] < 0
    ]

    # Validate rating range.
    invalid_ratings = df[
        ~df["morningstar_rating"].between(1, 5)
    ]

    df, duplicates = remove_exact_duplicates(df)

    print(
        "Expense ratio anomalies:",
        len(expense_anomalies)
    )

    print(
        "Negative Sharpe ratios:",
        len(negative_sharpe)
    )

    print(
        "Invalid Morningstar ratings:",
        len(invalid_ratings)
    )

    df.to_csv(
        PROCESSED_DIR / "clean_scheme_performance.csv",
        index=False
    )

    cleaning_summary.append({
        "dataset": "scheme_performance",
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": duplicates,
        "missing_values": int(df.isna().sum().sum()),
        "observations": (
            f"Expense anomalies: {len(expense_anomalies)}; "
            f"Negative Sharpe: {len(negative_sharpe)}; "
            f"Invalid ratings: {len(invalid_ratings)}"
        )
    })

    print("Saved: clean_scheme_performance.csv")


# ============================================================
# 10. CLEAN INVESTOR TRANSACTIONS
# ============================================================

def clean_transactions():

    print("\n" + "=" * 70)
    print("CLEANING INVESTOR TRANSACTIONS")
    print("=" * 70)

    file = locate_file("*08_investor_transactions.csv")

    df = pd.read_csv(
        file,
        dtype={"amfi_code": "string"}
    )

    original_rows = len(df)

    df = clean_text_columns(df)

    df["amfi_code"] = df["amfi_code"].str.strip()

    # Standardise transaction type.
    df["transaction_type"] = (
        df["transaction_type"]
        .str.lower()
        .str.strip()
    )

    transaction_mapping = {
        "sip": "SIP",
        "systematic investment plan": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "lump-sum": "Lumpsum",
        "redemption": "Redemption"
    }

    df["transaction_type"] = (
        df["transaction_type"]
        .map(transaction_mapping)
        .fillna(df["transaction_type"])
    )

    valid_types = [
        "SIP",
        "Lumpsum",
        "Redemption"
    ]

    invalid_types = df[
        ~df["transaction_type"].isin(valid_types)
    ]

    # Standardise KYC status.
    df["kyc_status"] = (
        df["kyc_status"]
        .str.lower()
        .str.strip()
        .map({
            "verified": "Verified",
            "pending": "Pending"
        })
        .fillna(df["kyc_status"])
    )

    valid_kyc = [
        "Verified",
        "Pending"
    ]

    invalid_kyc = df[
        ~df["kyc_status"].isin(valid_kyc)
    ]

    # Parse DD-MM-YYYY transaction dates.
    df = parse_date_column(
        df,
        "transaction_date",
        dayfirst=True
    )

    df = convert_numeric_columns(
        df,
        [
            "amount_inr",
            "annual_income_lakh"
        ]
    )

    invalid_amount = df[
        df["amount_inr"].isna()
        | (df["amount_inr"] <= 0)
    ]

    invalid_dates = df[
        df["transaction_date"].isna()
    ]

    print("Invalid transaction types:", len(invalid_types))
    print("Invalid KYC values:", len(invalid_kyc))
    print("Invalid transaction amounts:", len(invalid_amount))
    print("Invalid transaction dates:", len(invalid_dates))

    # Retain only valid transactions.
    df = df[
        df["transaction_type"].isin(valid_types)
        & df["kyc_status"].isin(valid_kyc)
        & (df["amount_inr"] > 0)
        & df["transaction_date"].notna()
    ].copy()

    df, duplicates = remove_exact_duplicates(df)

    df = df.sort_values(
        ["transaction_date", "investor_id"]
    )

    save_cleaned_dataset(
        df,
        "investor_transactions",
        original_rows,
        duplicates,
        notes=(
            f"Invalid types: {len(invalid_types)}; "
            f"Invalid KYC: {len(invalid_kyc)}; "
            f"Invalid amounts: {len(invalid_amount)}; "
            f"Invalid dates: {len(invalid_dates)}"
        )
    )


# ============================================================
# 11. CLEAN PORTFOLIO HOLDINGS
# ============================================================

def clean_portfolio_holdings():

    print("\n" + "=" * 70)
    print("CLEANING PORTFOLIO HOLDINGS")
    print("=" * 70)

    file = locate_file("*09_portfolio_holdings.csv")

    df = pd.read_csv(
        file,
        dtype={"amfi_code": "string"}
    )

    original_rows = len(df)

    df = clean_text_columns(df)

    df["amfi_code"] = df["amfi_code"].str.strip()

    df = parse_date_column(
        df,
        "portfolio_date"
    )

    df = convert_numeric_columns(
        df,
        [
            "weight_pct",
            "market_value_cr",
            "current_price_inr"
        ]
    )

    df = df.dropna(
        subset=[
            "amfi_code",
            "stock_symbol",
            "portfolio_date"
        ]
    ).copy()

    invalid_weights = df[
        (df["weight_pct"] < 0)
        | (df["weight_pct"] > 100)
    ]

    print("Invalid holding weights:", len(invalid_weights))

    df = df[
        df["weight_pct"].between(0, 100)
        & (df["market_value_cr"] >= 0)
        & (df["current_price_inr"] > 0)
    ].copy()

    df, duplicates = remove_exact_duplicates(df)

    df = df.sort_values(
        ["amfi_code", "portfolio_date", "stock_symbol"]
    )

    save_cleaned_dataset(
        df,
        "portfolio_holdings",
        original_rows,
        duplicates
    )


# ============================================================
# 12. CLEAN BENCHMARK INDICES
# ============================================================

def clean_benchmark_indices():

    print("\n" + "=" * 70)
    print("CLEANING BENCHMARK INDICES")
    print("=" * 70)

    file = locate_file("*10_benchmark_indices.csv")

    df = pd.read_csv(file)

    original_rows = len(df)

    df = clean_text_columns(df)

    df = parse_date_column(
        df,
        "date"
    )

    df = convert_numeric_columns(
        df,
        ["close_value"]
    )

    df = df.dropna(
        subset=["date", "index_name"]
    ).copy()

    df = df[
        df["close_value"] > 0
    ].copy()

    df, duplicates = remove_exact_duplicates(df)

    # Each index should have one closing value per date.
    df = df.drop_duplicates(
        subset=["date", "index_name"],
        keep="last"
    )

    df = df.sort_values(
        ["index_name", "date"]
    )

    save_cleaned_dataset(
        df,
        "benchmark_indices",
        original_rows,
        duplicates
    )


# ============================================================
# 13. EXECUTE ALL CLEANING FUNCTIONS
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("BLUESTOCK MUTUAL FUND ANALYTICS")
    print("DAY 2 - DATA CLEANING AND PREPROCESSING")
    print("=" * 70)

    cleaning_functions = [
        clean_fund_master,
        clean_nav_history,
        clean_aum,
        clean_sip,
        clean_category_inflows,
        clean_folio_count,
        clean_scheme_performance,
        clean_transactions,
        clean_portfolio_holdings,
        clean_benchmark_indices
    ]

    for function in cleaning_functions:

        try:
            function()

        except Exception as error:

            print("\nERROR:", function.__name__)
            print(error)

            raise

    # --------------------------------------------------------
    # 14. Final cleaning report
    # --------------------------------------------------------

    summary_df = pd.DataFrame(cleaning_summary)

    print("\n" + "=" * 70)
    print("FINAL DATA CLEANING SUMMARY")
    print("=" * 70)

    print(summary_df.to_string(index=False))

    print("\nTotal datasets processed:", len(summary_df))

    summary_file = (
        REPORT_DIR / "day2_cleaning_summary.csv"
    )

    summary_df.to_csv(
        summary_file,
        index=False
    )

    print("\nCleaning report saved:", summary_file)

    print("\nALL 10 DATASETS PROCESSED SUCCESSFULLY.")
