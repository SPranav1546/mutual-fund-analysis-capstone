
import pandas as pd
import numpy as np
from scipy.stats import linregress
from pathlib import Path

# --------------------------------------------------
# FILE PATHS AND SETTINGS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
BENCHMARK_FILE = BASE_DIR / "data" / "processed" / "clean_benchmark_indices.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "alpha_beta.csv"

TRADING_DAYS = 252

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

fund_returns = pd.read_csv(RETURNS_FILE)
benchmark_df = pd.read_csv(BENCHMARK_FILE)
fund_master = pd.read_csv(FUND_FILE)

fund_returns["date"] = pd.to_datetime(fund_returns["date"])
benchmark_df["date"] = pd.to_datetime(benchmark_df["date"])

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - ALPHA AND BETA ANALYSIS")
print("=" * 70)

# --------------------------------------------------
# CALCULATE NIFTY 100 DAILY RETURNS
# --------------------------------------------------

benchmark_names = benchmark_df["index_name"].dropna().unique()

print("\nAvailable benchmark indices:")
for name in benchmark_names:
    print("-", name)

normalized_names = (
    benchmark_df["index_name"]
    .astype(str)
    .str.upper()
    .str.replace(r"[\s_-]", "", regex=True)
)

nifty100 = benchmark_df[
    normalized_names == "NIFTY100"
].copy()

if nifty100.empty:
    raise ValueError(
        "NIFTY 100 benchmark was not found. "
        "Check the available benchmark index names above."
    )

nifty100 = nifty100.sort_values("date")

nifty100["benchmark_return"] = (
    nifty100["close_value"].pct_change()
)

nifty100 = nifty100[
    ["date", "benchmark_return"]
].dropna()

# --------------------------------------------------
# CALCULATE ALPHA AND BETA FOR EACH FUND
# --------------------------------------------------

results = []

for code, group in fund_returns.groupby("amfi_code"):

    group = group.sort_values("date")

    merged = pd.merge(
        group[["date", "daily_return"]],
        nifty100,
        on="date",
        how="inner"
    ).dropna()

    if len(merged) < 2:
        continue

    regression = linregress(
        merged["benchmark_return"],
        merged["daily_return"]
    )

    beta = regression.slope

    # Annualized Alpha = Daily Intercept * 252
    alpha_annual = regression.intercept * TRADING_DAYS

    results.append({
        "amfi_code": code,
        "alpha_annual_pct": alpha_annual * 100,
        "beta": beta,
        "r_squared": regression.rvalue ** 2,
        "p_value": regression.pvalue,
        "observations": len(merged)
    })

# --------------------------------------------------
# CREATE RESULTS DATAFRAME
# --------------------------------------------------

alpha_beta_df = pd.DataFrame(results)

alpha_beta_df = alpha_beta_df.merge(
    fund_master[
        ["amfi_code", "scheme_name", "fund_house", "category"]
    ],
    on="amfi_code",
    how="left"
)

alpha_beta_df["alpha_rank"] = (
    alpha_beta_df["alpha_annual_pct"]
    .rank(ascending=False, method="min")
    .astype("Int64")
)

alpha_beta_df = alpha_beta_df.sort_values(
    "alpha_annual_pct",
    ascending=False
)

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nALPHA AND BETA COMPARISON")
print("-" * 70)

print(
    alpha_beta_df[
        [
            "alpha_rank",
            "scheme_name",
            "alpha_annual_pct",
            "beta",
            "r_squared",
            "observations"
        ]
    ].to_string(index=False, float_format=lambda x: f"{x:.4f}")
)

# --------------------------------------------------
# SUMMARY AND VALIDATION
# --------------------------------------------------

print("\nALPHA SUMMARY")
print("-" * 70)
print(alpha_beta_df["alpha_annual_pct"].describe().round(4))

print("\nBETA SUMMARY")
print("-" * 70)
print(alpha_beta_df["beta"].describe().round(4))

print("\nDATA VALIDATION")
print("-" * 70)

print("Total schemes analysed:", len(alpha_beta_df))
print(
    "Missing Alpha values:",
    alpha_beta_df["alpha_annual_pct"].isna().sum()
)
print(
    "Missing Beta values:",
    alpha_beta_df["beta"].isna().sum()
)
print(
    "Infinite Alpha values:",
    np.isinf(alpha_beta_df["alpha_annual_pct"]).sum()
)
print(
    "Infinite Beta values:",
    np.isinf(alpha_beta_df["beta"]).sum()
)

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

alpha_beta_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 70)
print("ALPHA AND BETA ANALYSIS COMPLETED")
print("=" * 70)
