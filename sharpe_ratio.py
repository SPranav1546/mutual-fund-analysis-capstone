
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# DAY 3 - TASK 3: SHARPE RATIO
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "sharpe_ratio.csv"

RISK_FREE_RATE = 0.065
TRADING_DAYS = 252

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - SHARPE RATIO ANALYSIS")
print("=" * 70)

# Load datasets
returns_df = pd.read_csv(RETURNS_FILE)
fund_df = pd.read_csv(FUND_FILE)

# ============================================================
# CALCULATE SHARPE RATIO
# ============================================================

results = []

for code, group in returns_df.groupby("amfi_code"):

    daily_returns = group["daily_return"].dropna()

    annual_return = daily_returns.mean() * TRADING_DAYS
    annual_std = daily_returns.std() * np.sqrt(TRADING_DAYS)

    if annual_std > 0:

        sharpe = (
            annual_return - RISK_FREE_RATE
        ) / annual_std

    else:
        sharpe = np.nan

    results.append({
        "amfi_code": code,
        "annual_return_pct": annual_return * 100,
        "annual_volatility_pct": annual_std * 100,
        "risk_free_rate_pct": RISK_FREE_RATE * 100,
        "sharpe_ratio": sharpe
    })

sharpe_df = pd.DataFrame(results)

# Add scheme names
sharpe_df = sharpe_df.merge(
    fund_df[["amfi_code", "scheme_name", "fund_house", "category"]],
    on="amfi_code",
    how="left"
)

# Rank funds
sharpe_df["rank"] = (
    sharpe_df["sharpe_ratio"]
    .rank(ascending=False, method="min")
    .astype("Int64")
)

sharpe_df = sharpe_df.sort_values(
    "sharpe_ratio",
    ascending=False
)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\nSHARPE RATIO COMPARISON")
print("-" * 70)

print(
    sharpe_df[
        [
            "rank",
            "scheme_name",
            "annual_return_pct",
            "annual_volatility_pct",
            "sharpe_ratio"
        ]
    ].round(3).to_string(index=False)
)

print("\nSHARPE RATIO SUMMARY")
print("-" * 70)

print(sharpe_df["sharpe_ratio"].describe().round(3))

# ============================================================
# VALIDATION
# ============================================================

print("\nDATA VALIDATION")
print("-" * 70)

print("Total schemes:", len(sharpe_df))
print("Missing Sharpe ratios:", sharpe_df["sharpe_ratio"].isna().sum())
print("Infinite Sharpe ratios:", np.isinf(sharpe_df["sharpe_ratio"]).sum())

# ============================================================
# SAVE RESULTS
# ============================================================

sharpe_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 70)
print("SHARPE RATIO ANALYSIS COMPLETED")
print("=" * 70)
