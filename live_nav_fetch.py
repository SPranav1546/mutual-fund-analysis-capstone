
"""
Bluestock Fintech - Mutual Fund Analytics Capstone
Day 1: Live NAV Data Extraction

Fetches HDFC Top 100 Direct NAV history
from the mfapi.in public API.
"""

import requests
import pandas as pd

from pathlib import Path
from datetime import datetime


# ---------------------------------------------
# 1. Project configuration
# ---------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

SCHEME_CODE = 125497
SCHEME_NAME = "HDFC Top 100 Direct"

API_URL = f"https://api.mfapi.in/mf/{SCHEME_CODE}"


# ---------------------------------------------
# 2. Fetch API response
# ---------------------------------------------

def fetch_nav():

    print("=" * 60)
    print("FETCHING LIVE MUTUAL FUND NAV")
    print("=" * 60)

    print(f"Scheme: {SCHEME_NAME}")
    print(f"AMFI Code: {SCHEME_CODE}")

    try:

        response = requests.get(
            API_URL,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        print("\nAPI response received successfully.")

        # -------------------------------------
        # 3. Extract metadata and NAV records
        # -------------------------------------

        metadata = data.get("meta", {})
        nav_records = data.get("data", [])

        if data.get("status") != "SUCCESS":
            raise ValueError(
                f"API returned status: {data.get('status')}"
            )

        if not nav_records:
            raise ValueError("No NAV records received.")

        # -------------------------------------
        # 4. Convert JSON to Pandas DataFrame
        # -------------------------------------

        df = pd.DataFrame(nav_records)

        df["amfi_code"] = SCHEME_CODE

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        # Add scheme information
        df["scheme_name"] = metadata.get(
            "scheme_name",
            SCHEME_NAME
        )

        # Arrange columns
        df = df[
            ["amfi_code", "scheme_name", "date", "nav"]
        ]

        # -------------------------------------
        # 5. Save raw NAV data
        # -------------------------------------

        output_file = RAW_DIR / (
            "hdfc_top_100_direct_live_nav.csv"
        )

        df.to_csv(
            output_file,
            index=False
        )

        # -------------------------------------
        # 6. Display extraction summary
        # -------------------------------------

        print("\nNAV DATA EXTRACTION SUMMARY")
        print("-" * 60)

        print("Scheme:", SCHEME_NAME)
        print("AMFI Code:", SCHEME_CODE)
        print("Fund House:", metadata.get("fund_house"))
        print("Records fetched:", len(df))
        print("Latest NAV date:", df["date"].max())
        print("Latest NAV:", df.loc[df["date"].idxmax(), "nav"])

        print("\nFirst five records:")
        print(df.head())

        print("\nSaved file:", output_file)

        print("\nNAV FETCH COMPLETED SUCCESSFULLY.")

    except requests.exceptions.RequestException as error:

        print("API connection error:", error)

    except (ValueError, KeyError) as error:

        print("Data processing error:", error)


# ---------------------------------------------
# 7. Execute
# ---------------------------------------------

if __name__ == "__main__":
    fetch_nav()
