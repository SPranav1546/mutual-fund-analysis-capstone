"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 3 - Task 2: CAGR Calculation (Fixed Scheme-Name Lookup & Coverage Guard)

Fixes:
- Merges clean_fund_master.csv to populate real scheme_name, fund_house,
  category, and sub_category (previously clean_nav_history.csv lacked
  scheme_name, so AMFI codes were written into the scheme_name column).
- Computes 1Y and 3Y CAGR only when the NAV span supports them.
- Keeps cagr_5yr_pct explicitly NULL because NAV history covers
  2022-01-03 to 2026-05-29 (~4.40 years < 5.0 years required).
- Documents weekday-only NAV limitation and provisional AMFI identities.
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "clean_nav_history.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "cagr_analysis.csv"


def calculate_cagr(group, years):
    """Return annualised CAGR (%) if history covers at least `years`, else NaN."""
    end_row = group.iloc[-1]
    target_start = end_row["date"] - pd.DateOffset(years=years)

    if group["date"].min() > target_start:
        return np.nan

    eligible = group[group["date"] <= target_start]
    if eligible.empty:
        return np.nan

    start_row = eligible.iloc[-1]
    actual_years = (end_row["date"] - start_row["date"]).days / 365.25
    if actual_years <= 0 or start_row["nav"] <= 0:
        return np.nan

    return (((end_row["nav"] / start_row["nav"]) ** (1.0 / actual_years)) - 1.0) * 100.0


def main():
    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND ANALYTICS - CAGR ANALYSIS (CORRECTED)")
    print("=" * 75)

    df = pd.read_csv(INPUT_FILE)
    fund_df = pd.read_csv(FUND_FILE)

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)

    results = []
    for code, group in df.groupby("amfi_code"):
        group = group.sort_values("date")
        first_date = group["date"].min()
        latest_date = group["date"].max()
        history_years = (latest_date - first_date).days / 365.25

        cagr_5yr = calculate_cagr(group, 5)
        results.append({
            "amfi_code": code,
            "first_date": first_date.date(),
            "latest_date": latest_date.date(),
            "history_years": round(history_years, 2),
            "latest_nav": group["nav"].iloc[-1],
            "cagr_1yr_pct": calculate_cagr(group, 1),
            "cagr_3yr_pct": calculate_cagr(group, 3),
            "cagr_5yr_pct": cagr_5yr,
            "cagr_5yr_note": "NULL: history < 5 years" if pd.isna(cagr_5yr) else "OK",
        })

    cagr_df = pd.DataFrame(results)
    cagr_df = fund_df[
        ["amfi_code", "scheme_name", "fund_house", "category", "sub_category"]
    ].merge(cagr_df, on="amfi_code", how="right")

    # Sort descending by 3-year CAGR
    cagr_df = cagr_df.sort_values("cagr_3yr_pct", ascending=False).reset_index(drop=True)

    print("\nCAGR AVAILABILITY:")
    print(f"Total schemes: {len(cagr_df)}")
    print(f"History span: {cagr_df['history_years'].min():.2f} to {cagr_df['history_years'].max():.2f} years")
    print(f"1-year CAGR available: {cagr_df['cagr_1yr_pct'].notna().sum()} / {len(cagr_df)}")
    print(f"3-year CAGR available: {cagr_df['cagr_3yr_pct'].notna().sum()} / {len(cagr_df)}")
    print(f"5-year CAGR available: {cagr_df['cagr_5yr_pct'].notna().sum()} / {len(cagr_df)} (left NULL: span < 5 yrs)")

    print("\nTOP 5 BY 3-YEAR CAGR (PROVISIONAL - AMFI AUDIT PENDING):")
    print(
        cagr_df[["amfi_code", "scheme_name", "category", "cagr_1yr_pct", "cagr_3yr_pct", "cagr_5yr_pct"]]
        .head(5).round(2).to_string(index=False)
    )

    cagr_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved: {OUTPUT_FILE}")
    print("Note: NAV history is weekday-only (no holiday adjustments); scheme names are provisional.")


if __name__ == "__main__":
    main()
