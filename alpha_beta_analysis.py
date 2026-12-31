"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 3 - Alpha and Beta Analysis (Excess Returns & Category-Matched Benchmarks)

Methodology:
- Aligns fund and benchmark daily returns strictly by date (inner join).
- Uses consistent daily risk-free rate: Rf_daily = (1 + 0.065) ** (1 / 252) - 1.
- Excess returns:
      er_fund  = r_fund  - Rf_daily
      er_bench = r_bench - Rf_daily
- Beta = Cov(er_fund, er_bench) / Var(er_bench)  (matches OLS slope).
- Annualised Jensen's Alpha (%) = regression.intercept * 252 * 100.
- Maps each scheme to its closest available index in clean_benchmark_indices.csv
  and explicitly flags proxy benchmarks and low R-squared (< 0.10).

Important limitations:
- AMFI scheme-code identities are unverified (33 MISMATCH, 7 REVIEW), so
  benchmark pairings remain provisional/exploratory.
- Supplied NAV history contains weekday-only dates (no exchange holidays),
  resulting in near-zero R-squared vs benchmark indices.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import linregress

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
BENCHMARK_FILE = BASE_DIR / "data" / "processed" / "clean_benchmark_indices.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "alpha_beta.csv"

RISK_FREE_RATE_ANNUAL = 0.065
TRADING_DAYS = 252
RISK_FREE_RATE_DAILY = (1.0 + RISK_FREE_RATE_ANNUAL) ** (1.0 / TRADING_DAYS) - 1.0

# Map FundMaster benchmark label -> (available index_name, match_type)
BENCHMARK_MAP = {
    "NIFTY 100 TRI": ("NIFTY100", "DIRECT"),
    "NIFTY 50 TRI": ("NIFTY50", "DIRECT"),
    "NIFTY 500 TRI": ("NIFTY500", "DIRECT"),
    "NIFTY Large Midcap 250 TRI": ("NIFTY500", "PROXY"),
    "NIFTY Midcap 150 TRI": ("NIFTY_MIDCAP150", "DIRECT"),
    "NIFTY Midcap 50 TRI": ("NIFTY_MIDCAP150", "PROXY"),
    "BSE 250 SmallCap TRI": ("BSE_SMALLCAP", "DIRECT"),
    "CRISIL Dynamic Gilt Index": ("CRISIL_GILT", "DIRECT"),
    "CRISIL Liquid Fund AI Index": ("CRISIL_LIQUID", "DIRECT"),
    "CRISIL Short Term Bond Index": ("CRISIL_LIQUID", "PROXY"),
}


def main():
    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND ANALYTICS - ALPHA & BETA (JENSEN CAPM EXCESS RETURN)")
    print("=" * 75)
    print(f"Annual Rf: {RISK_FREE_RATE_ANNUAL * 100:.2f}% | Daily Rf: {RISK_FREE_RATE_DAILY * 100:.6f}%")

    fund_returns = pd.read_csv(RETURNS_FILE)
    benchmark_df = pd.read_csv(BENCHMARK_FILE)
    fund_master = pd.read_csv(FUND_FILE)

    fund_returns["date"] = pd.to_datetime(fund_returns["date"])
    benchmark_df["date"] = pd.to_datetime(benchmark_df["date"])

    # Precompute daily returns for every benchmark index
    bench_returns_map = {}
    for idx_name, grp in benchmark_df.groupby("index_name"):
        g = grp.sort_values("date").copy()
        g["benchmark_return"] = g["close_value"].pct_change()
        bench_returns_map[idx_name] = g[["date", "benchmark_return"]].dropna()

    bm_lookup = fund_master.set_index("amfi_code")["benchmark"].to_dict()

    results = []
    for code, group in fund_returns.groupby("amfi_code"):
        raw_bm = bm_lookup.get(code, "")
        idx_name, match_type = BENCHMARK_MAP.get(raw_bm, ("NIFTY100", "FALLBACK_PROXY"))
        if idx_name not in bench_returns_map:
            idx_name, match_type = "NIFTY100", "FALLBACK_PROXY"

        bench_ret_df = bench_returns_map[idx_name]
        merged = pd.merge(
            group[["date", "daily_return"]].sort_values("date"),
            bench_ret_df,
            on="date",
            how="inner",
        ).dropna()

        if len(merged) < 2:
            continue

        er_fund = merged["daily_return"] - RISK_FREE_RATE_DAILY
        er_bench = merged["benchmark_return"] - RISK_FREE_RATE_DAILY

        bench_var = er_bench.var(ddof=1)
        cov_matrix = np.cov(er_fund, er_bench, ddof=1)
        beta_cov = (cov_matrix[0, 1] / bench_var) if bench_var > 0 else np.nan

        reg = linregress(er_bench, er_fund)
        alpha_annual = reg.intercept * TRADING_DAYS
        r_squared = reg.rvalue ** 2

        results.append({
            "amfi_code": code,
            "benchmark_declared": raw_bm,
            "benchmark_used": idx_name,
            "benchmark_match_type": match_type,
            "risk_free_rate_pct": RISK_FREE_RATE_ANNUAL * 100.0,
            "alpha_annual_pct": alpha_annual * 100.0,
            "beta": beta_cov,
            "beta_ols_check": reg.slope,
            "r_squared": r_squared,
            "p_value": reg.pvalue,
            "observations": len(merged),
            "low_r2_warning": "LOW_R2_EXPLORATORY" if r_squared < 0.10 else "OK",
        })

    alpha_beta_df = pd.DataFrame(results)
    alpha_beta_df = alpha_beta_df.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category", "sub_category"]],
        on="amfi_code",
        how="left",
    )
    alpha_beta_df["alpha_rank"] = (
        alpha_beta_df["alpha_annual_pct"]
        .rank(ascending=False, method="min")
        .astype("Int64")
    )
    alpha_beta_df = alpha_beta_df.sort_values("alpha_annual_pct", ascending=False).reset_index(drop=True)

    # Sanity check: covariance/variance beta == OLS slope
    max_beta_diff = (alpha_beta_df["beta"] - alpha_beta_df["beta_ols_check"]).abs().max()
    print(f"Max |beta_cov - beta_ols|: {max_beta_diff:.2e}")
    print(f"Low R-squared (< 0.10) count: {(alpha_beta_df['r_squared'] < 0.10).sum()} / {len(alpha_beta_df)}")
    print("Benchmark match types:", alpha_beta_df["benchmark_match_type"].value_counts().to_dict())

    print("\nTOP 10 BY JENSEN'S ALPHA (EXPLORATORY):")
    print(
        alpha_beta_df[
            ["alpha_rank", "amfi_code", "benchmark_used", "benchmark_match_type", "alpha_annual_pct", "beta", "r_squared", "low_r2_warning"]
        ].head(10).round(4).to_string(index=False)
    )

    alpha_beta_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved: {OUTPUT_FILE}")
    print("WARNING: Near-zero R-squared reflects weekday-only / uncorrelated supplied NAV vs benchmark data; treat Alpha/Beta as exploratory only.")


if __name__ == "__main__":
    main()
