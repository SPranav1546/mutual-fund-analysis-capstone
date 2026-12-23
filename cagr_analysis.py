
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# DAY 3 - TASK 2: CAGR CALCULATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "clean_nav_history.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "cagr_analysis.csv"

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - CAGR ANALYSIS")
print("=" * 70)

# Load NAV history
df = pd.read_csv(INPUT_FILE)

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values(
    ["amfi_code", "date"]
).reset_index(drop=True)

# ============================================================
# CAGR FUNCTION
# ============================================================

def calculate_cagr(group, years):

    start_date = group["date"].max() - pd.DateOffset(years=years)

    eligible = group[group["date"] <= start_date]

    if eligible.empty:
        return np.nan

    start_row = eligible.iloc[-1]
    end_row = group.iloc[-1]

    actual_years = (
        (end_row["date"] - start_row["date"]).days / 365.25
    )

    if actual_years <= 0 or start_row["nav"] <= 0:
        return np.nan

    cagr = (
        (end_row["nav"] / start_row["nav"])
        ** (1 / actual_years)
    ) - 1

    return cagr * 100


# ============================================================
# CALCULATE CAGR FOR ALL SCHEMES
# ============================================================

results = []

for code, group in df.groupby("amfi_code"):

    group = group.sort_values("date")

    scheme_name = (
        group["scheme_name"].iloc[0]
        if "scheme_name" in group.columns
        else str(code)
    )

    latest_date = group["date"].max()
    latest_nav = group["nav"].iloc[-1]

    results.append({
        "amfi_code": code,
        "scheme_name": scheme_name,
        "latest_date": latest_date.date(),
        "latest_nav": latest_nav,
        "cagr_1yr_pct": calculate_cagr(group, 1),
        "cagr_3yr_pct": calculate_cagr(group, 3),
        "cagr_5yr_pct": calculate_cagr(group, 5)
    })


cagr_df = pd.DataFrame(results)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\nCAGR COMPARISON TABLE")
print("-" * 70)

print(
    cagr_df.round(2).to_string(index=False)
)

print("\nCAGR AVAILABILITY")
print("-" * 70)

print("Total schemes:", len(cagr_df))
print("1-year CAGR available:", cagr_df["cagr_1yr_pct"].notna().sum())
print("3-year CAGR available:", cagr_df["cagr_3yr_pct"].notna().sum())
print("5-year CAGR available:", cagr_df["cagr_5yr_pct"].notna().sum())

# ============================================================
# TOP 5 SCHEMES BY 3-YEAR CAGR
# ============================================================

print("\nTOP 5 SCHEMES BY 3-YEAR CAGR")
print("-" * 70)

print(
    cagr_df.nlargest(5, "cagr_3yr_pct")[
        ["scheme_name", "cagr_3yr_pct"]
    ].round(2).to_string(index=False)
)

# ============================================================
# SAVE RESULTS
# ============================================================

cagr_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 70)
print("CAGR ANALYSIS COMPLETED")
print("=" * 70)
