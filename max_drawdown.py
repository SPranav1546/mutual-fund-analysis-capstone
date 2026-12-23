
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

NAV_FILE = BASE_DIR / "data" / "processed" / "clean_nav_history.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "max_drawdown.csv"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

nav_df = pd.read_csv(NAV_FILE)
fund_df = pd.read_csv(FUND_FILE)

nav_df["date"] = pd.to_datetime(nav_df["date"])

nav_df = nav_df.sort_values(
    ["amfi_code", "date"]
)

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - MAXIMUM DRAWDOWN ANALYSIS")
print("=" * 70)

# --------------------------------------------------
# CALCULATE MAXIMUM DRAWDOWN
# --------------------------------------------------

results = []

for code, group in nav_df.groupby("amfi_code"):

    group = group.sort_values("date").copy()

    group["running_max"] = group["nav"].cummax()

    group["drawdown"] = (
        group["nav"] / group["running_max"]
    ) - 1

    trough_index = group["drawdown"].idxmin()

    max_drawdown = group.loc[trough_index, "drawdown"]
    trough_date = group.loc[trough_index, "date"]

    # Find the latest peak date before or on the trough date
    peak_candidates = group.loc[
        (group["date"] <= trough_date)
        & (group["nav"] == group.loc[trough_index, "running_max"])
    ]

    peak_date = peak_candidates.iloc[-1]["date"]

    peak_nav = group.loc[trough_index, "running_max"]
    trough_nav = group.loc[trough_index, "nav"]

    results.append({
        "amfi_code": code,
        "max_drawdown_pct": max_drawdown * 100,
        "peak_date": peak_date,
        "trough_date": trough_date,
        "peak_nav": peak_nav,
        "trough_nav": trough_nav
    })

# --------------------------------------------------
# MERGE FUND DETAILS
# --------------------------------------------------

drawdown_df = pd.DataFrame(results)

drawdown_df = drawdown_df.merge(
    fund_df[
        ["amfi_code", "scheme_name", "fund_house", "category"]
    ],
    on="amfi_code",
    how="left"
)

drawdown_df = drawdown_df.sort_values(
    "max_drawdown_pct",
    ascending=True
)

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nMAXIMUM DRAWDOWN COMPARISON")
print("-" * 70)

print(
    drawdown_df[
        [
            "scheme_name",
            "max_drawdown_pct",
            "peak_date",
            "trough_date",
            "peak_nav",
            "trough_nav"
        ]
    ].to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\nMAXIMUM DRAWDOWN SUMMARY")
print("-" * 70)

print(drawdown_df["max_drawdown_pct"].describe().round(4))

print("\nDATA VALIDATION")
print("-" * 70)

print("Total schemes:", len(drawdown_df))
print(
    "Missing drawdown values:",
    drawdown_df["max_drawdown_pct"].isna().sum()
)
print(
    "Infinite drawdown values:",
    np.isinf(drawdown_df["max_drawdown_pct"]).sum()
)

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

drawdown_df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 70)
print("MAXIMUM DRAWDOWN ANALYSIS COMPLETED")
print("=" * 70)
