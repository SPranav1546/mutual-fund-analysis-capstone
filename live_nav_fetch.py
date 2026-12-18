
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 1: Live NAV Data Extraction

Fetches:
1. Capstone-specified AMFI code 125497.
2. HDFC Top 100 Direct Growth, now renamed
   HDFC Large Cap Fund, AMFI code 119018.

Validates actual API metadata and saves raw NAV CSV files.
"""

import requests
import pandas as pd

from pathlib import Path


# ------------------------------------------------
# 1. Project configuration
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

API_BASE_URL = "https://api.mfapi.in/mf"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

SCHEMES = [
    {
        "code": 125497,
        "expected_fund_house": "SBI",
        "expected_keywords": ["SBI", "SMALL CAP", "DIRECT", "GROWTH"],
        "filename": "amfi_125497_nav_history.csv"
    },
    {
        "code": 119018,
        "expected_fund_house": "HDFC",
        "expected_keywords": ["HDFC", "LARGE CAP", "DIRECT", "GROWTH"],
        "filename": "hdfc_top_100_direct_nav.csv"
    }
]


# ------------------------------------------------
# 2. Fetch NAV data
# ------------------------------------------------

def fetch_scheme_nav(scheme):

    code = scheme["code"]

    print("\n" + "=" * 65)
    print(f"FETCHING NAV FOR AMFI CODE: {code}")
    print("=" * 65)

    url = f"{API_BASE_URL}/{code}"

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if data.get("status") != "SUCCESS":
        raise ValueError(
            f"API request failed for AMFI code {code}"
        )

    metadata = data.get("meta", {})
    records = data.get("data", [])

    if not records:
        raise ValueError(
            f"No NAV records found for code {code}"
        )

    actual_name = metadata.get("scheme_name", "")
    fund_house = metadata.get("fund_house", "")

    # ------------------------------------------------
    # 3. Validate scheme identity
    # ------------------------------------------------

    expected_fund_house = scheme["expected_fund_house"]

    if expected_fund_house.upper() not in fund_house.upper():
        raise ValueError(
            f"Fund house mismatch for code {code}.\n"
            f"Expected: {expected_fund_house}\n"
            f"Received: {fund_house}"
        )

    for keyword in scheme["expected_keywords"]:

        if keyword.upper() not in actual_name.upper():

            raise ValueError(
                f"Scheme identity mismatch for code {code}.\n"
                f"Missing keyword: {keyword}\n"
                f"Received: {actual_name}"
            )

    print("Scheme identity verified successfully.")

    # ------------------------------------------------
    # 4. Convert JSON into DataFrame
    # ------------------------------------------------

    df = pd.DataFrame(records)

    df["amfi_code"] = code
    df["scheme_name"] = actual_name
    df["fund_house"] = fund_house

    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    df["nav"] = pd.to_numeric(
        df["nav"],
        errors="coerce"
    )

    df = df[
        [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "date",
            "nav"
        ]
    ]

    # ------------------------------------------------
    # 5. Data validation
    # ------------------------------------------------

    if df.isnull().any().any():
        raise ValueError(
            f"Missing or invalid values found for code {code}"
        )

    if (df["nav"] <= 0).any():
        raise ValueError(
            f"Invalid NAV values found for code {code}"
        )

    if df.duplicated(["amfi_code", "date"]).any():
        raise ValueError(
            f"Duplicate NAV dates found for code {code}"
        )

    # ------------------------------------------------
    # 6. Save raw CSV
    # ------------------------------------------------

    output_file = RAW_DIR / scheme["filename"]

    df.to_csv(
        output_file,
        index=False
    )

    # ------------------------------------------------
    # 7. Display extraction summary
    # ------------------------------------------------

    latest = df.loc[df["date"].idxmax()]

    print("\nNAV EXTRACTION SUMMARY")
    print("-" * 65)

    print("AMFI Code:", code)
    print("Scheme Name:", actual_name)
    print("Fund House:", fund_house)
    print("Records Fetched:", len(df))
    print("Latest NAV Date:", latest["date"].date())
    print("Latest NAV:", round(latest["nav"], 4))

    print("\nFirst Five Records:")
    print(df.head())

    print("\nSaved File:", output_file)

    return True


# ------------------------------------------------
# 8. Main execution
# ------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)
    print("BLUESTOCK MUTUAL FUND NAV EXTRACTION")
    print("=" * 65)

    successful = 0

    for scheme in SCHEMES:

        try:

            fetch_scheme_nav(scheme)
            successful += 1

        except requests.exceptions.RequestException as error:

            print("\nAPI CONNECTION ERROR:", error)

        except (ValueError, KeyError) as error:

            print("\nDATA VALIDATION ERROR:", error)

    print("\n" + "=" * 65)
    print("FINAL EXTRACTION STATUS")
    print("=" * 65)

    print("Total schemes:", len(SCHEMES))
    print("Successful downloads:", successful)

    if successful == len(SCHEMES):
        print("\nALL NAV DOWNLOADS COMPLETED SUCCESSFULLY.")
    else:
        print("\nSOME DOWNLOADS REQUIRE INVESTIGATION.")
