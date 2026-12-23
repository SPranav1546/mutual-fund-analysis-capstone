
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

CAGR_FILE = PROCESSED_DIR / "cagr_analysis.csv"
SHARPE_FILE = PROCESSED_DIR / "sharpe_ratio.csv"
DRAWDOWN_FILE = PROCESSED_DIR / "max_drawdown.csv"
FUND_FILE = PROCESSED_DIR / "clean_fund_master.csv"

OUTPUT_FILE = PROCESSED_DIR / "fund_scorecard.csv"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

cagr_df = pd.read_csv(CAGR_FILE)
sharpe_df = pd.read_csv(SHARPE_FILE)
drawdown_df = pd.read_csv(DRAWDOWN_FILE)
fund_df = pd.read_csv(FUND_FILE)

print("=" * 75)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 3 - COMPOSITE FUND SCORECARD")
print("=" * 75)

# --------------------------------------------------
# SELECT REQUIRED COLUMNS
# --------------------------------------------------

cagr_df = cagr_df[
    ["amfi_code", "cagr_3yr_pct"]
]

sharpe_df = sharpe_df[
    ["amfi_code", "sharpe_ratio"]
]

drawdown_df = drawdown_df[
    ["amfi_code", "max_drawdown_pct"]
]

fund_df = fund_df[
    [
        "amfi_code",
        "scheme_name",
        "fund_house",
        "category",
        "expense_ratio_pct"
    ]
]

# --------------------------------------------------
# MERGE ALL METRICS
# --------------------------------------------------

scorecard = (
    fund_df
    .merge(cagr_df, on="amfi_code", how="left")
    .merge(sharpe_df, on="amfi_code", how="left")
    .merge(drawdown_df, on="amfi_code", how="left")
)

# --------------------------------------------------
# RANK EACH METRIC
# --------------------------------------------------

scorecard["cagr_rank"] = scorecard[
    "cagr_3yr_pct"
].rank(ascending=False, method="min")

scorecard["sharpe_rank"] = scorecard[
    "sharpe_ratio"
].rank(ascending=False, method="min")

# Lower expense ratio is better
scorecard["expense_rank"] = scorecard[
    "expense_ratio_pct"
].rank(ascending=True, method="min")

# Less negative drawdown is better
scorecard["drawdown_rank"] = scorecard[
    "max_drawdown_pct"
].rank(ascending=False, method="min")

# --------------------------------------------------
# CONVERT RANKS TO SCORES OUT OF 100
# --------------------------------------------------

total_funds = len(scorecard)

def rank_to_score(rank, total):
    if pd.isna(rank) or total <= 1:
        return np.nan

    return ((total - rank) / (total - 1)) * 100

scorecard["cagr_score"] = scorecard["cagr_rank"].apply(
    lambda rank: rank_to_score(rank, total_funds)
)

scorecard["sharpe_score"] = scorecard["sharpe_rank"].apply(
    lambda rank: rank_to_score(rank, total_funds)
)

scorecard["expense_score"] = scorecard["expense_rank"].apply(
    lambda rank: rank_to_score(rank, total_funds)
)

scorecard["drawdown_score"] = scorecard["drawdown_rank"].apply(
    lambda rank: rank_to_score(rank, total_funds)
)

# --------------------------------------------------
# WEIGHTED COMPOSITE SCORE
# --------------------------------------------------

# Alpha excluded until benchmark data is validated.
# Remaining weights are rescaled to total 100%.

weights = {
    "cagr_score": 30 / 80,
    "sharpe_score": 25 / 80,
    "expense_score": 15 / 80,
    "drawdown_score": 10 / 80
}

scorecard["fund_score"] = (
    scorecard["cagr_score"] * weights["cagr_score"]
    + scorecard["sharpe_score"] * weights["sharpe_score"]
    + scorecard["expense_score"] * weights["expense_score"]
    + scorecard["drawdown_score"] * weights["drawdown_score"]
)

scorecard["score_rank"] = (
    scorecard["fund_score"]
    .rank(ascending=False, method="min")
    .astype("Int64")
)

scorecard = scorecard.sort_values(
    "fund_score",
    ascending=False
)

# --------------------------------------------------
# DISPLAY TOP 10 FUNDS
# --------------------------------------------------

print("\nTOP 10 MUTUAL FUNDS")
print("-" * 75)

print(
    scorecard[
        [
            "score_rank",
            "scheme_name",
            "cagr_3yr_pct",
            "sharpe_ratio",
            "expense_ratio_pct",
            "max_drawdown_pct",
            "fund_score"
        ]
    ].head(10).to_string(
        index=False,
        float_format=lambda x: f"{x:.2f}"
    )
)

# --------------------------------------------------
# DISPLAY BOTTOM 5 FUNDS
# --------------------------------------------------

print("\nBOTTOM 5 MUTUAL FUNDS")
print("-" * 75)

print(
    scorecard[
        ["score_rank", "scheme_name", "fund_score"]
    ].tail(5).to_string(index=False)
)

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

print("\nDATA VALIDATION")
print("-" * 75)

print("Total schemes:", len(scorecard))
print("Missing fund scores:", scorecard["fund_score"].isna().sum())
print("Minimum score:", round(scorecard["fund_score"].min(), 2))
print("Maximum score:", round(scorecard["fund_score"].max(), 2))

print("\nSCORING WEIGHTS USED")
print("-" * 75)
print("3-Year CAGR: 37.50%")
print("Sharpe Ratio: 31.25%")
print("Expense Ratio: 18.75%")
print("Maximum Drawdown: 12.50%")
print("Alpha: Excluded pending benchmark validation")

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

scorecard.to_csv(OUTPUT_FILE, index=False)

print("\nSaved:", OUTPUT_FILE)

print("\n" + "=" * 75)
print("FUND SCORECARD COMPLETED")
print("=" * 75)
