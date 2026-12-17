
"""
Fetch live mutual fund NAV data from MFAPI.
"""

import requests
import pandas as pd
from pathlib import Path


SCHEMES = {
    "SBI Bluechip": "119551",
    "ICICI Bluechip": "120503",
    "Nippon Large Cap": "118632",
    "Axis Bluechip": "119092",
    "Kotak Bluechip": "120841",
    "HDFC Top 100 Direct": "125497",
}


def fetch_nav():
    """Fetch NAV history for the five selected mutual funds."""

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    for fund_name, scheme_code in SCHEMES.items():

        url = f"https://api.mfapi.in/mf/{scheme_code}"

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            result = response.json()

            nav_data = pd.DataFrame(result["data"])

            nav_data["scheme_code"] = scheme_code
            nav_data["fund_name"] = fund_name

            filename = fund_name.lower().replace(" ", "_")
            file_path = output_dir / f"{filename}_nav.csv"

            nav_data.to_csv(file_path, index=False)

            print(f"Successfully fetched: {fund_name}")

        except (requests.RequestException, ValueError, KeyError) as error:
            print(f"Failed to fetch {fund_name}: {error}")


if __name__ == "__main__":
    fetch_nav()
