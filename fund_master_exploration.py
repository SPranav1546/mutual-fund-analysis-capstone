
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 1: Fund Master Exploration

Objectives:
1. Explore unique fund houses.
2. Explore categories and sub-categories.
3. Explore risk grades.
4. Understand AMFI scheme codes.
5. Display scheme distribution and summary statistics.
"""

import pandas as pd

from pathlib import Path


# ------------------------------------------------
# 1. Project configuration
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Locate Fund Master CSV
files = list(
    RAW_DIR.glob("*01_fund_master.csv")
)

if not files:
    raise FileNotFoundError(
        "Fund Master CSV not found in data/raw/"
    )

df = pd.read_csv(files[0])

# Treat AMFI codes as identifiers
df["amfi_code"] = df["amfi_code"].astype("string")


# ------------------------------------------------
# 2. Basic dataset information
# ------------------------------------------------

print("=" * 70)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 1 - FUND MASTER EXPLORATION")
print("=" * 70)

print("\nDATASET OVERVIEW")
print("-" * 70)

print("Dataset shape:", df.shape)
print("Total schemes:", len(df))
print("Unique AMFI codes:", df["amfi_code"].nunique())


# ------------------------------------------------
# 3. Explore unique fund houses
# ------------------------------------------------

print("\n" + "=" * 70)
print("1. UNIQUE FUND HOUSES")
print("=" * 70)

fund_houses = sorted(
    df["fund_house"].dropna().unique()
)

print("Total fund houses:", len(fund_houses))

for i, house in enumerate(fund_houses, start=1):
    print(f"{i}. {house}")


# ------------------------------------------------
# 4. Explore unique categories
# ------------------------------------------------

print("\n" + "=" * 70)
print("2. UNIQUE CATEGORIES")
print("=" * 70)

categories = sorted(
    df["category"].dropna().unique()
)

print("Total categories:", len(categories))

for i, category in enumerate(categories, start=1):
    print(f"{i}. {category}")


# ------------------------------------------------
# 5. Explore unique sub-categories
# ------------------------------------------------

print("\n" + "=" * 70)
print("3. UNIQUE SUB-CATEGORIES")
print("=" * 70)

sub_categories = sorted(
    df["sub_category"].dropna().unique()
)

print("Total sub-categories:", len(sub_categories))

for i, sub_category in enumerate(
    sub_categories, start=1
):
    print(f"{i}. {sub_category}")


# ------------------------------------------------
# 6. Explore risk grades
# ------------------------------------------------

print("\n" + "=" * 70)
print("4. UNIQUE RISK GRADES")
print("=" * 70)

risk_grades = sorted(
    df["risk_category"].dropna().unique()
)

print("Total risk grades:", len(risk_grades))

for i, grade in enumerate(risk_grades, start=1):
    print(f"{i}. {grade}")


# ------------------------------------------------
# 7. Fund house distribution
# ------------------------------------------------

print("\n" + "=" * 70)
print("5. SCHEME DISTRIBUTION BY FUND HOUSE")
print("=" * 70)

print(
    df["fund_house"]
    .value_counts()
    .to_string()
)


# ------------------------------------------------
# 8. Category distribution
# ------------------------------------------------

print("\n" + "=" * 70)
print("6. SCHEME DISTRIBUTION BY CATEGORY")
print("=" * 70)

print(
    df["category"]
    .value_counts()
    .to_string()
)


# ------------------------------------------------
# 9. Sub-category distribution
# ------------------------------------------------

print("\n" + "=" * 70)
print("7. SCHEME DISTRIBUTION BY SUB-CATEGORY")
print("=" * 70)

print(
    df["sub_category"]
    .value_counts()
    .to_string()
)


# ------------------------------------------------
# 10. Risk grade distribution
# ------------------------------------------------

print("\n" + "=" * 70)
print("8. SCHEME DISTRIBUTION BY RISK GRADE")
print("=" * 70)

print(
    df["risk_category"]
    .value_counts()
    .to_string()
)


# ------------------------------------------------
# 11. AMFI scheme code exploration
# ------------------------------------------------

print("\n" + "=" * 70)
print("9. AMFI SCHEME CODE EXPLORATION")
print("=" * 70)

print("\nSample AMFI codes:")

print(
    df[
        ["amfi_code", "scheme_name", "fund_house"]
    ].head(15).to_string(index=False)
)

print("\nAMFI code statistics:")

code_lengths = df["amfi_code"].str.len()

print("Minimum code length:", code_lengths.min())
print("Maximum code length:", code_lengths.max())

print(
    "Unique AMFI codes:",
    df["amfi_code"].nunique()
)

print(
    "Duplicate AMFI codes:",
    df["amfi_code"].duplicated().sum()
)


# ------------------------------------------------
# 12. Plan distribution
# ------------------------------------------------

print("\n" + "=" * 70)
print("10. SCHEME DISTRIBUTION BY PLAN")
print("=" * 70)

print(
    df["plan"]
    .value_counts()
    .to_string()
)


# ------------------------------------------------
# 13. Fund master observations
# ------------------------------------------------

print("\n" + "=" * 70)
print("11. FUND MASTER SUMMARY")
print("=" * 70)

print("Total schemes:", len(df))
print("Total fund houses:", df["fund_house"].nunique())
print("Total categories:", df["category"].nunique())
print("Total sub-categories:", df["sub_category"].nunique())
print("Total risk grades:", df["risk_category"].nunique())

print("\nExpense Ratio Statistics:")

print(
    df["expense_ratio_pct"].describe().round(2)
)

print("\nExit Load Statistics:")

print(
    df["exit_load_pct"].describe().round(2)
)


# ------------------------------------------------
# 14. Final output
# ------------------------------------------------

print("\n" + "=" * 70)
print("FUND MASTER EXPLORATION COMPLETED")
print("=" * 70)
