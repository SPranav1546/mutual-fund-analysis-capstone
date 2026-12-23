
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# DAY 3 - TASK 4: SORTINO RATIO
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "sortino_ratio.csv"

RISK_FREE_RATE = 0.065
TRADING_DAYS = 252

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - SORTINO RATIO ANALYSIS")
print("=" * 70)

# Load datasets
returns_df = pd.read_csv(RETURNS_FILE)
fund_df = pd.read_csv(FUND_FILE)

# ============================================================
# CALCULATE SORTINO RATIO
# ============================================================

results = []

for code, group in returns_df.groupby("amfi_code"):

    daily_returns = group["daily_return"].dropna()

    annual_return = daily_returns.mean() * TRADING_DAYS

    # Downside deviation: negative daily returns only
    negative_returns = daily_returns[daily_returns < 0]

    downside_std = negative_returns.std() * np.sqrt(TRADING_DAYS)

    if downside_std > 0:

        sortino = (
            annual_return - RISK_FREE_RATE
        ) / downside_std

    else:
        sortino = np.nan

    results.append({

        "amfi_code": code,
        "annual_return_pct": annual_return * 100,
        "downside_deviation_pct": downside_std * 100,
        "sortino_ratio": sortino

    })


sortino_df = pd.DataFrame(results)

# Add scheme details
sortino_df = sortino_df.merge(
    fund_df[
        ["amfi_code", "scheme_name", "fund_house", "category"]
    ],
    on="amfi_code",
    how="left"
)

# Rank funds
sortino_df["rank"] = (
    sortino_df["sortino_ratio"]
    .rank(ascending=False, method="min")
    .astype("Int64")
)

sortino_df = sortino_df.sort_values(
    "sortino_ratio",
    ascending=False
)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\nSORTINO RATIO COMPARISON")
print("-" * 70)

print(
    sortino_df[
        [
            "rank",
            "scheme_name",
            "annual_return_pct",
            "downside_deviation_pct",
            "sortino_ratio"
        ]
    ].round(3).to_string(index=False)
)

print("\nSORTINO RATIO SUMMARY")
print("-" * 70)

print(sortino_df["sortino_ratio"].describe().round(3))

# ============================================================
# DATA VALIDATION
# ============================================================

print("\nDATA VALIDATION")
print("-" * 70)

print("Total schemes:", len(sortino_df))
print("Missing Sortino ratios:", sortino_df["sortino_ratio"].isna().sum())
print("Infinite Sortino ratios:", np.isinf(sortino_df["sortino_ratio"]).sum())

# ============================================================
# SAVE RESULTS
# ============================================================

sortino_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 70)
print("SORTINO RATIO ANALYSIS COMPLETED")
print("=" * 70)
