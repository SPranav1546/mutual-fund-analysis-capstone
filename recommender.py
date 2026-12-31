"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Educational Risk-Based Mutual Fund Recommender (CLI + Library)

Improvements:
- Supports non-blocking CLI arguments (--risk Low|Moderate|High --top-n N).
- Falls back to interactive prompt only when --risk is omitted.
- Ranks funds using validated recomputed Sharpe ratio from
  data/processed/sharpe_ratio.csv (Rf = 6.5% p.a., compounded daily, 252 periods)
  instead of suspicious supplied Sharpe ratios in clean_scheme_performance.csv.
- Displays AMFI mapping audit warnings and weekday-only NAV caveats.
- Clearly framed as an EDUCATIONAL demonstration tool — NOT investment advice.

Examples:
    python recommender.py --risk Low --top-n 3
    python recommender.py --risk Moderate
    python recommender.py --risk High --top-n 5
"""

import argparse
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

SHARPE_FILE = PROCESSED_DIR / "sharpe_ratio.csv"
PERF_FILE = PROCESSED_DIR / "clean_scheme_performance.csv"
CAGR_FILE = PROCESSED_DIR / "cagr_analysis.csv"
DRAWDOWN_FILE = PROCESSED_DIR / "max_drawdown.csv"
AUDIT_FILE = PROCESSED_DIR / "scheme_code_audit.csv"

RISK_MAPPING = {
    "Low": ["Low"],
    "Moderate": ["Moderate"],
    "High": ["High", "Moderately High", "Very High"],
}


def load_recommendation_dataset():
    """Merge validated Sharpe, CAGR, drawdown, risk grade, and optional audit status."""
    sharpe_df = pd.read_csv(SHARPE_FILE)
    perf_df = pd.read_csv(PERF_FILE)[["amfi_code", "risk_grade", "expense_ratio_pct"]]
    cagr_df = pd.read_csv(CAGR_FILE)[["amfi_code", "cagr_3yr_pct"]]
    dd_df = pd.read_csv(DRAWDOWN_FILE)[["amfi_code", "max_drawdown_pct"]]

    merged = (
        sharpe_df.merge(perf_df, on="amfi_code", how="left")
        .merge(cagr_df, on="amfi_code", how="left")
        .merge(dd_df, on="amfi_code", how="left")
    )

    if AUDIT_FILE.exists():
        audit_df = pd.read_csv(AUDIT_FILE)[["amfi_code", "status"]].rename(
            columns={"status": "amfi_audit_status"}
        )
        merged = merged.merge(audit_df, on="amfi_code", how="left")
    else:
        merged["amfi_audit_status"] = "UNVERIFIED"

    merged["sharpe_ratio"] = pd.to_numeric(merged["sharpe_ratio"], errors="coerce")
    return merged.dropna(subset=["sharpe_ratio", "amfi_code"])


def recommend_funds(risk_appetite, top_n=3):
    """Return top N schemes for Low, Moderate, or High risk appetite using validated Sharpe."""
    normalized = str(risk_appetite).strip().title()
    if normalized not in RISK_MAPPING:
        raise ValueError("Invalid risk appetite. Choose Low, Moderate, or High.")
    if top_n <= 0:
        raise ValueError("--top-n must be a positive integer.")

    data = load_recommendation_dataset()
    accepted_grades = RISK_MAPPING[normalized]
    filtered = data[data["risk_grade"].isin(accepted_grades)].copy()

    result = (
        filtered.sort_values("sharpe_ratio", ascending=False)
        .drop_duplicates(subset=["amfi_code"])
        .head(top_n)
    )

    cols = [
        "amfi_code",
        "scheme_name",
        "fund_house",
        "risk_grade",
        "sharpe_ratio",
        "supplied_sharpe_ratio",
        "supplied_sharpe_flag",
        "cagr_3yr_pct",
        "max_drawdown_pct",
        "amfi_audit_status",
    ]
    available_cols = [c for c in cols if c in result.columns]
    return result[available_cols]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Educational risk-based mutual fund recommender (validated Sharpe ratio)."
    )
    parser.add_argument(
        "--risk",
        type=str,
        choices=["Low", "Moderate", "High", "low", "moderate", "high"],
        help="Risk appetite: Low, Moderate, or High (omit for interactive prompt).",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=3,
        help="Number of schemes to display (default: 3).",
    )
    return parser.parse_args()


def print_warnings():
    print("\n" + "=" * 78)
    print("DATA QUALITY & EDUCATIONAL DISCLAIMERS")
    print("=" * 78)
    print("- EDUCATIONAL ONLY: Outputs are NOT personalised investment advice.")
    print("- AMFI MAPPING WARNING: All 40 scheme codes are unverified (33 MISMATCH, 7 REVIEW).")
    print("  Treat AMFI code as the primary identifier; scheme names are provisional.")
    print("- METRIC BASIS: Ranked using recomputed Sharpe ratio (Rf = 6.5% p.a., compounded")
    print("  daily, 252 weekday periods). Suspicious supplied Sharpe values (e.g. 7.68)")
    print("  are shown separately for audit transparency only.")
    print("- NAV LIMITATION: Supplied NAV history is weekday-only (no holiday adjustment).")


def main():
    args = parse_args()
    print("BLUESTOCK MUTUAL FUND RECOMMENDER (EDUCATIONAL DEMONSTRATION)")
    print("Available risk appetites: Low, Moderate, High")

    choice = args.risk
    if choice is None:
        choice = input("Enter your risk appetite (Low/Moderate/High): ")

    try:
        result = recommend_funds(choice, top_n=args.top_n)
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)

    print(f"\nTOP {len(result)} SCHEMES FOR '{choice.strip().title()}' RISK APPETITE (VALIDATED SHARPE):")
    if result.empty:
        print("No matching schemes found.")
    else:
        print(result.round(3).to_string(index=False))

    print_warnings()


if __name__ == "__main__":
    main()
