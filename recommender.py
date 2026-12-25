
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "clean_scheme_performance.csv"
)

RISK_MAPPING = {
    "Low": ["Low"],
    "Moderate": ["Moderate"],
    "High": ["High", "Moderately High", "Very High"]
}

def recommend_funds(risk_appetite, top_n=3):

    risk_appetite = risk_appetite.strip().title()

    if risk_appetite not in RISK_MAPPING:
        raise ValueError(
            "Choose Low, Moderate, or High."
        )

    data = pd.read_csv(DATA_FILE)

    data["sharpe_ratio"] = pd.to_numeric(
        data["sharpe_ratio"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["sharpe_ratio", "amfi_code"]
    )

    accepted_grades = RISK_MAPPING[risk_appetite]

    filtered = data[
        data["risk_grade"].isin(accepted_grades)
    ].copy()

    result = (
        filtered.sort_values(
            "sharpe_ratio",
            ascending=False
        )
        .drop_duplicates(subset=["amfi_code"])
        .head(top_n)
    )

    return result[
        [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "risk_grade",
            "sharpe_ratio",
            "return_3yr_pct",
            "max_drawdown_pct"
        ]
    ]

if __name__ == "__main__":

    print("MUTUAL FUND RECOMMENDER")
    print("Available risk appetites: Low, Moderate, High")

    choice = input(
        "Enter your risk appetite: "
    )

    try:
        result = recommend_funds(choice)

        print("\nTOP FUND RECOMMENDATIONS")
        print(result.to_string(index=False))

    except ValueError as error:
        print("Error:", error)
