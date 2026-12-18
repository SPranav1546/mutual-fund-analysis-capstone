
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 1: AMFI Code Validation and Data Quality Assessment

Objectives:
1. Validate Fund Master AMFI codes against NAV History.
2. Identify missing and additional codes.
3. Check duplicate records.
4. Validate NAV values.
5. Compare live API metadata against Fund Master.
6. Generate a data quality report.
"""

import pandas as pd

from pathlib import Path


# ------------------------------------------------
# 1. Project configuration
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def locate_file(pattern):

    files = list(RAW_DIR.glob(pattern))

    if not files:
        raise FileNotFoundError(
            f"File not found: {pattern}"
        )

    return files[0]


# ------------------------------------------------
# 2. Load datasets
# ------------------------------------------------

print("=" * 75)
print("BLUESTOCK MUTUAL FUND ANALYTICS")
print("DAY 1 - AMFI CODE VALIDATION")
print("=" * 75)

fund_master_file = locate_file("*01_fund_master.csv")
nav_history_file = locate_file("*02_nav_history.csv")

fund_master = pd.read_csv(fund_master_file)
nav_history = pd.read_csv(nav_history_file)

# Preserve codes as identifiers
fund_master["amfi_code"] = (
    fund_master["amfi_code"].astype("string").str.strip()
)

nav_history["amfi_code"] = (
    nav_history["amfi_code"].astype("string").str.strip()
)

print("\nDATASETS LOADED")
print("-" * 75)

print("Fund Master shape:", fund_master.shape)
print("NAV History shape:", nav_history.shape)


# ------------------------------------------------
# 3. Extract unique AMFI codes
# ------------------------------------------------

master_codes = set(
    fund_master["amfi_code"].dropna()
)

nav_codes = set(
    nav_history["amfi_code"].dropna()
)

print("\n" + "=" * 75)
print("1. AMFI CODE SUMMARY")
print("=" * 75)

print("Unique codes in Fund Master:", len(master_codes))
print("Unique codes in NAV History:", len(nav_codes))


# ------------------------------------------------
# 4. Check missing AMFI codes
# ------------------------------------------------

missing_codes = master_codes - nav_codes

print("\n" + "=" * 75)
print("2. FUND MASTER CODES MISSING FROM NAV HISTORY")
print("=" * 75)

if missing_codes:

    print("Missing AMFI codes:", sorted(missing_codes))

else:

    print("All Fund Master codes exist in NAV History.")


# ------------------------------------------------
# 5. Check additional NAV codes
# ------------------------------------------------

extra_codes = nav_codes - master_codes

print("\n" + "=" * 75)
print("3. EXTRA AMFI CODES IN NAV HISTORY")
print("=" * 75)

if extra_codes:

    print("Additional NAV codes:", sorted(extra_codes))

else:

    print("No additional AMFI codes found.")


# ------------------------------------------------
# 6. Check duplicate codes in Fund Master
# ------------------------------------------------

duplicate_master_codes = (
    fund_master["amfi_code"].duplicated().sum()
)

print("\n" + "=" * 75)
print("4. DUPLICATE FUND MASTER CODES")
print("=" * 75)

print("Duplicate AMFI codes:", duplicate_master_codes)


# ------------------------------------------------
# 7. Check duplicate NAV records
# ------------------------------------------------

nav_history["date"] = pd.to_datetime(
    nav_history["date"],
    errors="coerce"
)

duplicate_nav_records = (
    nav_history.duplicated(
        subset=["amfi_code", "date"]
    ).sum()
)

print("\n" + "=" * 75)
print("5. DUPLICATE NAV RECORDS")
print("=" * 75)

print(
    "Duplicate scheme-date combinations:",
    duplicate_nav_records
)


# ------------------------------------------------
# 8. Validate NAV values
# ------------------------------------------------

nav_history["nav"] = pd.to_numeric(
    nav_history["nav"],
    errors="coerce"
)

invalid_nav = (
    nav_history["nav"].isna()
    | (nav_history["nav"] <= 0)
).sum()

print("\n" + "=" * 75)
print("6. NAV VALUE VALIDATION")
print("=" * 75)

print("Invalid NAV values:", invalid_nav)

print(
    "Missing NAV dates:",
    nav_history["date"].isna().sum()
)


# ------------------------------------------------
# 9. Check AMFI metadata discrepancies
# ------------------------------------------------

print("\n" + "=" * 75)
print("7. LIVE API METADATA VALIDATION")
print("=" * 75)

api_files = [
    "amfi_125497_nav_history.csv",
    "hdfc_top_100_direct_nav.csv",
    "sbi_bluechip_nav.csv",
    "icici_bluechip_nav.csv",
    "nippon_large_cap_nav.csv",
    "axis_bluechip_nav.csv",
    "kotak_bluechip_nav.csv"
]

metadata_issues = []

for filename in api_files:

    file_path = RAW_DIR / filename

    if not file_path.exists():
        continue

    api_df = pd.read_csv(file_path)

    if api_df.empty:
        continue

    code = str(api_df["amfi_code"].iloc[0])

    api_name = str(api_df["scheme_name"].iloc[0])

    api_house = str(api_df["fund_house"].iloc[0])

    matching_master = fund_master[
        fund_master["amfi_code"] == code
    ]

    if matching_master.empty:

        print(
            f"\nAMFI {code}: Not present in Fund Master."
        )

        metadata_issues.append({
            "amfi_code": code,
            "api_scheme_name": api_name,
            "master_scheme_name": "Not found",
            "api_fund_house": api_house,
            "master_fund_house": "Not found",
            "issue": "Code absent from Fund Master"
        })

        continue

    master_name = str(
        matching_master["scheme_name"].iloc[0]
    )

    master_house = str(
        matching_master["fund_house"].iloc[0]
    )

    # Check fund house consistency
    if api_house.strip().casefold() != master_house.strip().casefold():

        issue = "Fund house mismatch"

        metadata_issues.append({
            "amfi_code": code,
            "api_scheme_name": api_name,
            "master_scheme_name": master_name,
            "api_fund_house": api_house,
            "master_fund_house": master_house,
            "issue": issue
        })

        print(f"\nAMFI {code}: {issue}")

    else:

        print(f"\nAMFI {code}: Fund house matches.")

        # Names may differ due to renaming or formatting.
        if api_name.strip().casefold() != master_name.strip().casefold():

            print("  Scheme name difference detected.")
            print("  API:", api_name)
            print("  Master:", master_name)


# ------------------------------------------------
# 10. Generate data quality summary
# ------------------------------------------------

print("\n" + "=" * 75)
print("8. FINAL DATA QUALITY SUMMARY")
print("=" * 75)

total_master = len(master_codes)
total_nav = len(nav_codes)

coverage = (
    (total_master - len(missing_codes)) / total_master * 100
    if total_master else 0
)

print("Fund Master unique codes:", total_master)
print("NAV History unique codes:", total_nav)

print("Missing AMFI codes:", len(missing_codes))
print("Extra AMFI codes:", len(extra_codes))

print("Duplicate Fund Master codes:", duplicate_master_codes)

print("Duplicate NAV records:", duplicate_nav_records)

print("Invalid NAV values:", invalid_nav)

print("API metadata discrepancies:", len(metadata_issues))

print(f"AMFI code coverage: {coverage:.2f}%")


# ------------------------------------------------
# 11. Save data quality report
# ------------------------------------------------

report_lines = [
    "# Day 1 - Data Quality Summary",
    "",
    "## Dataset Overview",
    "",
    f"- Fund Master records: {len(fund_master)}",
    f"- NAV History records: {len(nav_history)}",
    f"- Unique Fund Master AMFI codes: {total_master}",
    f"- Unique NAV History AMFI codes: {total_nav}",
    "",
    "## AMFI Code Validation",
    "",
    f"- Missing AMFI codes: {len(missing_codes)}",
    f"- Extra NAV codes: {len(extra_codes)}",
    f"- AMFI code coverage: {coverage:.2f}%",
    "",
    "### Missing Codes",
    "",
    str(sorted(missing_codes)),
    "",
    "### Additional NAV Codes",
    "",
    str(sorted(extra_codes)),
    "",
    "## Data Quality Checks",
    "",
    f"- Duplicate Fund Master codes: {duplicate_master_codes}",
    f"- Duplicate NAV records: {duplicate_nav_records}",
    f"- Invalid NAV values: {invalid_nav}",
    "",
    "## API Metadata Discrepancies",
    ""
]

if metadata_issues:

    for issue in metadata_issues:

        report_lines.append(
            f"- AMFI {issue['amfi_code']}: {issue['issue']}"
        )

else:

    report_lines.append("No fund-house discrepancies detected.")

report_lines.extend([
    "",
    "## Important Observation",
    "",
    "AMFI code 125497 is identified as HDFC Top 100 Direct "
    "in the supplied Fund Master, but mfapi.in returned "
    "SBI Small Cap Fund - Direct Plan - Growth.",
    "",
    "The discrepancy must be investigated and preserved "
    "in the project documentation. Neither source has "
    "been modified."
])

report_file = REPORT_DIR / "day1_data_quality_summary.md"

report_file.write_text(
    "\n".join(report_lines),
    encoding="utf-8"
)

print("\nData quality report saved to:")
print(report_file)

print("\nAMFI VALIDATION COMPLETED.")
