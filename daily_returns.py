
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# DAY 3 - TASK 1: DAILY RETURN CALCULATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "clean_nav_history.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - DAILY RETURN CALCULATION")
print("=" * 70)

# Load NAV history
nav_df = pd.read_csv(INPUT_FILE)

nav_df["date"] = pd.to_datetime(nav_df["date"])

nav_df = nav_df.sort_values(
    ["amfi_code", "date"]
).reset_index(drop=True)

# Calculate daily returns for each scheme
nav_df["daily_return"] = (
    nav_df.groupby("amfi_code")["nav"].pct_change()
)

# Remove first observation of each scheme
returns_df = nav_df.dropna(
    subset=["daily_return"]
).copy()

# ============================================================
# 1. DATASET SUMMARY
# ============================================================

print("\nDATASET SUMMARY")
print("-" * 70)

print("Original NAV records:", len(nav_df))
print("Daily return records:", len(returns_df))
print("Unique schemes:", returns_df["amfi_code"].nunique())

# ============================================================
# 2. RETURN DISTRIBUTION
# ============================================================

print("\nDAILY RETURN DISTRIBUTION")
print("-" * 70)

print(returns_df["daily_return"].describe().round(4))

print("\nPOSITIVE RETURNS:", (returns_df["daily_return"] > 0).sum())
print("NEGATIVE RETURNS:", (returns_df["daily_return"] < 0).sum())
print("ZERO RETURNS:", (returns_df["daily_return"] == 0).sum())

# ============================================================
# 3. DATA VALIDATION
# ============================================================

print("\nDATA VALIDATION")
print("-" * 70)

print("Missing returns:", returns_df["daily_return"].isna().sum())
print("Infinite returns:", np.isinf(returns_df["daily_return"]).sum())
print("Invalid NAV values:", (returns_df["nav"] <= 0).sum())

# Flag unusually large daily movements for investigation
extreme_returns = returns_df[
    returns_df["daily_return"].abs() > 0.10
]

print("Returns exceeding +/-10%:", len(extreme_returns))

# ============================================================
# 4. SAVE DAILY RETURNS
# ============================================================

returns_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\nFirst five records:")
print(returns_df.head().to_string(index=False))

print("\n" + "=" * 70)
print("DAILY RETURN CALCULATION COMPLETED")
print("=" * 70)
