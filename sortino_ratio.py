"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 3 - Task 4: Sortino Ratio (Documented Downside Deviation)

Methodology:
- Annual Minimum Acceptable Return (MAR) = Risk-free rate = 6.5% p.a. (0.065)
- Daily MAR = (1 + 0.065) ** (1 / 252) - 1
- Textbook downside deviation (semi-deviation relative to MAR):
      downside_diff_t = min(r_t - MAR_daily, 0)
      downside_dev_daily = sqrt(mean(downside_diff_t ** 2))
      downside_dev_ann   = downside_dev_daily * sqrt(252)
- Sortino Ratio = ((mean(r_t) - MAR_daily) * 252) / downside_dev_ann
- Also exports 'negative_return_std_pct' (std of strictly negative daily returns)
  purely for transparent comparison against the earlier approximation.

Limitation: NAV history exhibits a weekday-only pattern (Mon-Fri, no holiday gaps);
results are provisional pending exchange-calendar and AMFI mapping validation.
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

RETURNS_FILE = BASE_DIR / "data" / "processed" / "daily_returns.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "clean_fund_master.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "sortino_ratio.csv"

MAR_ANNUAL = 0.065
TRADING_DAYS = 252
MAR_DAILY = (1.0 + MAR_ANNUAL) ** (1.0 / TRADING_DAYS) - 1.0


def main():
    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND ANALYTICS - SORTINO RATIO (SEMI-DEVIATION)")
    print("=" * 75)
    print(f"MAR (Annual): {MAR_ANNUAL * 100:.2f}% | MAR (Daily compounded): {MAR_DAILY * 100:.6f}%")
    print(f"Downside deviation: LPM2 semi-deviation below MAR, annualised by sqrt({TRADING_DAYS})")

    returns_df = pd.read_csv(RETURNS_FILE)
    fund_df = pd.read_csv(FUND_FILE)

    results = []
    for code, group in returns_df.groupby("amfi_code"):
        daily_returns = group["daily_return"].dropna()

        annual_return = daily_returns.mean() * TRADING_DAYS
        annual_excess = (daily_returns.mean() - MAR_DAILY) * TRADING_DAYS

        # Textbook downside deviation relative to daily MAR (all observations in denominator)
        shortfall = np.minimum(daily_returns - MAR_DAILY, 0.0)
        downside_dev_daily = np.sqrt(np.mean(shortfall ** 2))
        downside_dev_ann = downside_dev_daily * np.sqrt(TRADING_DAYS)

        sortino = (annual_excess / downside_dev_ann) if (downside_dev_ann > 0) else np.nan

        # Keep negative-only sample std for audit comparison (not used in Sortino denominator)
        neg_returns = daily_returns[daily_returns < 0]
        neg_std_ann = (neg_returns.std(ddof=1) * np.sqrt(TRADING_DAYS)) if len(neg_returns) > 1 else np.nan

        results.append({
            "amfi_code": code,
            "observations": len(daily_returns),
            "annual_return_pct": annual_return * 100.0,
            "mar_annual_pct": MAR_ANNUAL * 100.0,
            "downside_deviation_pct": downside_dev_ann * 100.0,
            "negative_return_std_pct": neg_std_ann * 100.0 if pd.notna(neg_std_ann) else np.nan,
            "sortino_ratio": sortino,
        })

    sortino_df = pd.DataFrame(results)
    sortino_df = sortino_df.merge(
        fund_df[["amfi_code", "scheme_name", "fund_house", "category"]],
        on="amfi_code",
        how="left",
    )
    sortino_df["rank"] = (
        sortino_df["sortino_ratio"]
        .rank(ascending=False, method="min")
        .astype("Int64")
    )
    sortino_df = sortino_df.sort_values("sortino_ratio", ascending=False).reset_index(drop=True)

    print("\nTOP 10 BY SORTINO RATIO:")
    print(
        sortino_df[
            ["rank", "amfi_code", "scheme_name", "annual_return_pct", "downside_deviation_pct", "sortino_ratio"]
        ].head(10).round(3).to_string(index=False)
    )

    print("\nDATA VALIDATION:")
    print("Total schemes:", len(sortino_df))
    print("Missing Sortino ratios:", int(sortino_df["sortino_ratio"].isna().sum()))
    print("Infinite Sortino ratios:", int(np.isinf(sortino_df["sortino_ratio"].fillna(0)).sum()))

    sortino_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved: {OUTPUT_FILE}")
    print("Note: Weekday-only NAV series; AMFI identities remain unverified.")


if __name__ == "__main__":
    main()
