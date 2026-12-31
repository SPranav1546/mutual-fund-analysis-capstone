"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 3 - Task 3: Sharpe Ratio (Validated Recomputation)

Methodology:
- Annual risk-free rate (Rf): 6.5% p.a. (0.065)
- Daily risk-free rate: Rf_daily = (1 + Rf) ** (1 / 252) - 1
- Annualisation factor: 252 periods (weekday-only dataset convention;
  supplied NAV history contains Mon-Fri observations with no exchange
  holiday gaps, so results are provisional/exploratory).
- Recomputed Sharpe = (mean(r_daily - Rf_daily) / std(r_daily, ddof=1)) * sqrt(252)
- Preserves supplied clean_scheme_performance.csv Sharpe separately as
  'supplied_sharpe_ratio' and flags suspicious supplied entries (e.g.
  Liquid funds where supplied sharpe_ratio == return_3yr_pct).
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
SUPPLIED_PERF_FILE = BASE_DIR / "data" / "processed" / "clean_scheme_performance.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "sharpe_ratio.csv"

RISK_FREE_RATE_ANNUAL = 0.065
TRADING_DAYS = 252
RISK_FREE_RATE_DAILY = (1.0 + RISK_FREE_RATE_ANNUAL) ** (1.0 / TRADING_DAYS) - 1.0


def flag_supplied_sharpe(row):
    """Flag suspicious supplied Sharpe values without overwriting them."""
    sup = row.get("supplied_sharpe_ratio")
    r3 = row.get("supplied_return_3yr_pct")
    comp = row.get("sharpe_ratio")
    if pd.isna(sup):
        return "MISSING"
    if pd.notna(r3) and np.isclose(sup, r3, atol=0.01) and sup > 3.0:
        return "SUSPICIOUS_EQUALS_3Y_RETURN"
    if abs(sup) > 3.0:
        return "SUSPICIOUS_EXTREME"
    if pd.notna(comp) and abs(sup - comp) > 1.5:
        return "LARGE_GAP_VS_RECOMPUTED"
    return "OK"


def main():
    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND ANALYTICS - SHARPE RATIO ANALYSIS (VALIDATED)")
    print("=" * 75)
    print(f"Annual Rf: {RISK_FREE_RATE_ANNUAL * 100:.2f}% | Daily Rf (compounded): {RISK_FREE_RATE_DAILY * 100:.6f}%")
    print(f"Annualisation: {TRADING_DAYS} weekday periods (NAV history is weekday-only; not holiday-adjusted)")

    returns_df = pd.read_csv(RETURNS_FILE)
    fund_df = pd.read_csv(FUND_FILE)
    supplied_df = pd.read_csv(SUPPLIED_PERF_FILE)

    results = []
    for code, group in returns_df.groupby("amfi_code"):
        daily_returns = group["daily_return"].dropna()
        excess_daily = daily_returns - RISK_FREE_RATE_DAILY

        mean_daily_return = daily_returns.mean()
        mean_excess_daily = excess_daily.mean()
        std_daily = daily_returns.std(ddof=1)

        annual_return_arith = mean_daily_return * TRADING_DAYS
        annual_excess_arith = mean_excess_daily * TRADING_DAYS
        annual_vol = std_daily * np.sqrt(TRADING_DAYS)

        sharpe = (annual_excess_arith / annual_vol) if (annual_vol > 0) else np.nan

        results.append({
            "amfi_code": code,
            "observations": len(daily_returns),
            "annual_return_pct": annual_return_arith * 100.0,
            "annual_volatility_pct": annual_vol * 100.0,
            "risk_free_rate_pct": RISK_FREE_RATE_ANNUAL * 100.0,
            "daily_rf_pct": RISK_FREE_RATE_DAILY * 100.0,
            "sharpe_ratio": sharpe,
        })

    sharpe_df = pd.DataFrame(results)

    # Merge fund metadata
    sharpe_df = sharpe_df.merge(
        fund_df[["amfi_code", "scheme_name", "fund_house", "category", "sub_category"]],
        on="amfi_code",
        how="left",
    )

    # Preserve supplied Sharpe separately for transparent reconciliation
    supplied_subset = supplied_df[
        ["amfi_code", "sharpe_ratio", "return_3yr_pct", "std_dev_ann_pct"]
    ].rename(
        columns={
            "sharpe_ratio": "supplied_sharpe_ratio",
            "return_3yr_pct": "supplied_return_3yr_pct",
            "std_dev_ann_pct": "supplied_std_dev_pct",
        }
    )
    sharpe_df = sharpe_df.merge(supplied_subset, on="amfi_code", how="left")
    sharpe_df["supplied_sharpe_flag"] = sharpe_df.apply(flag_supplied_sharpe, axis=1)

    sharpe_df["rank"] = (
        sharpe_df["sharpe_ratio"]
        .rank(ascending=False, method="min")
        .astype("Int64")
    )
    sharpe_df = sharpe_df.sort_values("sharpe_ratio", ascending=False).reset_index(drop=True)

    print("\nTOP 10 BY RECOMPUTED SHARPE RATIO:")
    print(
        sharpe_df[
            ["rank", "amfi_code", "scheme_name", "annual_return_pct", "annual_volatility_pct", "sharpe_ratio", "supplied_sharpe_ratio", "supplied_sharpe_flag"]
        ].head(10).round(3).to_string(index=False)
    )

    print("\nSUSPICIOUS SUPPLIED SHARPE ENTRIES:")
    flagged = sharpe_df[sharpe_df["supplied_sharpe_flag"] != "OK"]
    print(f"Count flagged: {len(flagged)} / {len(sharpe_df)}")
    if not flagged.empty:
        print(
            flagged[
                ["amfi_code", "scheme_name", "category", "supplied_sharpe_ratio", "supplied_return_3yr_pct", "sharpe_ratio", "supplied_sharpe_flag"]
            ].round(3).to_string(index=False)
        )

    sharpe_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved: {OUTPUT_FILE}")
    print("Note: AMFI scheme-code identities remain unverified (33 MISMATCH, 7 REVIEW).")


if __name__ == "__main__":
    main()
