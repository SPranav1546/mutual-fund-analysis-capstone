
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

NAV_FILE = PROCESSED_DIR / "clean_nav_history.csv"
BENCHMARK_FILE = PROCESSED_DIR / "clean_benchmark_indices.csv"
RETURNS_FILE = PROCESSED_DIR / "daily_returns.csv"
SCORECARD_FILE = PROCESSED_DIR / "fund_scorecard.csv"

CHART_FILE = REPORTS_DIR / "benchmark_comparison.png"
TRACKING_ERROR_FILE = PROCESSED_DIR / "tracking_error.csv"

TRADING_DAYS = 252

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

nav_df = pd.read_csv(NAV_FILE)
benchmark_df = pd.read_csv(BENCHMARK_FILE)
returns_df = pd.read_csv(RETURNS_FILE)
scorecard_df = pd.read_csv(SCORECARD_FILE)

nav_df["date"] = pd.to_datetime(nav_df["date"])
benchmark_df["date"] = pd.to_datetime(benchmark_df["date"])
returns_df["date"] = pd.to_datetime(returns_df["date"])

print("=" * 75)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - BENCHMARK COMPARISON AND TRACKING ERROR")
print("=" * 75)

# --------------------------------------------------
# SELECT TOP 5 FUNDS
# --------------------------------------------------

top_funds = scorecard_df.sort_values(
    "fund_score",
    ascending=False
).head(5)

print("\nTOP 5 FUNDS SELECTED")
print("-" * 75)

print(
    top_funds[
        ["scheme_name", "fund_score"]
    ].to_string(index=False)
)

# --------------------------------------------------
# SELECT BENCHMARKS
# --------------------------------------------------

selected_benchmarks = ["NIFTY50", "NIFTY100"]

benchmark_df = benchmark_df[
    benchmark_df["index_name"].isin(selected_benchmarks)
].copy()

benchmark_df = benchmark_df.sort_values(
    ["index_name", "date"]
)

# --------------------------------------------------
# IDENTIFY THREE-YEAR PERIOD
# --------------------------------------------------

latest_date = min(
    nav_df["date"].max(),
    benchmark_df["date"].max()
)

start_date = latest_date - pd.DateOffset(years=3)

print("\nANALYSIS PERIOD")
print("-" * 75)
print("Start date:", start_date.date())
print("End date:", latest_date.date())

# --------------------------------------------------
# PREPARE NORMALIZED NAV SERIES
# --------------------------------------------------

plt.figure(figsize=(15, 8))

for _, fund in top_funds.iterrows():

    code = fund["amfi_code"]
    scheme_name = fund["scheme_name"]

    fund_data = nav_df[
        nav_df["amfi_code"] == code
    ].copy()

    fund_data = fund_data[
        (fund_data["date"] >= start_date)
        & (fund_data["date"] <= latest_date)
    ].sort_values("date")

    if fund_data.empty:
        continue

    base_nav = fund_data["nav"].iloc[0]

    fund_data["indexed_value"] = (
        fund_data["nav"] / base_nav
    ) * 100

    plt.plot(
        fund_data["date"],
        fund_data["indexed_value"],
        label=scheme_name
    )

# --------------------------------------------------
# PREPARE NORMALIZED BENCHMARK SERIES
# --------------------------------------------------

for benchmark_name in selected_benchmarks:

    benchmark_data = benchmark_df[
        benchmark_df["index_name"] == benchmark_name
    ].copy()

    benchmark_data = benchmark_data[
        (benchmark_data["date"] >= start_date)
        & (benchmark_data["date"] <= latest_date)
    ].sort_values("date")

    if benchmark_data.empty:
        continue

    base_value = benchmark_data["close_value"].iloc[0]

    benchmark_data["indexed_value"] = (
        benchmark_data["close_value"] / base_value
    ) * 100

    plt.plot(
        benchmark_data["date"],
        benchmark_data["indexed_value"],
        linestyle="--",
        linewidth=2,
        label=benchmark_name
    )

# --------------------------------------------------
# CHART FORMATTING
# --------------------------------------------------

plt.title(
    "Top 5 Mutual Funds vs NIFTY 50 and NIFTY 100 (3 Years)",
    fontsize=15
)

plt.xlabel("Date")
plt.ylabel("Growth of 100 (Base = 100)")

plt.legend(
    loc="best",
    fontsize=8
)

plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    CHART_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# --------------------------------------------------
# CALCULATE BENCHMARK DAILY RETURNS
# --------------------------------------------------

benchmark_returns = benchmark_df.sort_values(
    ["index_name", "date"]
).copy()

benchmark_returns["benchmark_return"] = (
    benchmark_returns.groupby("index_name")[
        "close_value"
    ].pct_change()
)

# --------------------------------------------------
# CALCULATE TRACKING ERROR
# --------------------------------------------------

tracking_results = []

for _, fund in top_funds.iterrows():

    code = fund["amfi_code"]
    scheme_name = fund["scheme_name"]

    fund_data = returns_df[
        returns_df["amfi_code"] == code
    ][["date", "daily_return"]].copy()

    fund_data = fund_data[
        (fund_data["date"] >= start_date)
        & (fund_data["date"] <= latest_date)
    ]

    for benchmark_name in selected_benchmarks:

        benchmark_data = benchmark_returns[
            benchmark_returns["index_name"] == benchmark_name
        ][["date", "benchmark_return"]].copy()

        benchmark_data = benchmark_data[
            (benchmark_data["date"] >= start_date)
            & (benchmark_data["date"] <= latest_date)
        ]

        merged = pd.merge(
            fund_data,
            benchmark_data,
            on="date",
            how="inner"
        ).dropna()

        if len(merged) < 2:
            tracking_error = np.nan
        else:
            active_returns = (
                merged["daily_return"]
                - merged["benchmark_return"]
            )

            tracking_error = (
                active_returns.std() * np.sqrt(TRADING_DAYS) * 100
            )

        tracking_results.append({
            "amfi_code": code,
            "scheme_name": scheme_name,
            "benchmark": benchmark_name,
            "tracking_error_pct": tracking_error,
            "observations": len(merged)
        })

# --------------------------------------------------
# SAVE TRACKING ERROR RESULTS
# --------------------------------------------------

tracking_df = pd.DataFrame(tracking_results)

tracking_df = tracking_df.sort_values(
    ["benchmark", "tracking_error_pct"]
)

print("\nTRACKING ERROR COMPARISON")
print("-" * 75)

print(
    tracking_df[
        [
            "scheme_name",
            "benchmark",
            "tracking_error_pct",
            "observations"
        ]
    ].to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("\nDATA VALIDATION")
print("-" * 75)

print("Top funds selected:", len(top_funds))
print("Tracking error records:", len(tracking_df))
print(
    "Missing tracking errors:",
    tracking_df["tracking_error_pct"].isna().sum()
)

print("\nChart saved:", CHART_FILE)
print("Tracking error saved:", TRACKING_ERROR_FILE)

tracking_df.to_csv(
    TRACKING_ERROR_FILE,
    index=False
)

print("\n" + "=" * 75)
print("BENCHMARK COMPARISON COMPLETED")
print("=" * 75)
