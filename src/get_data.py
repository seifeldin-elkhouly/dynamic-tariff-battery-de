"""Download the data for the project and save it as clean CSV files."""

import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent   # the project folder
sys.path.append(str(ROOT))                      # so Python finds config.py
import config

RAW = ROOT / "data" / "raw"                     # original downloads
PROCESSED = ROOT / "data" / "processed"         # clean tables
RAW.mkdir(parents=True, exist_ok=True)          # create the folder if it is missing
PROCESSED.mkdir(parents=True, exist_ok=True)

SMARD_URL = "https://www.smard.de/app/chart_data/4169/DE-LU"   # 4169 = day-ahead price

def download(url, file):
    """Download a file once. Next time, use the saved copy."""
    if not file.exists():
        answer = requests.get(url, timeout=30)          # ask the website
        answer.raise_for_status()                       # stop if there is an error
        file.write_text(answer.text, encoding="utf-8")  # save the original
        time.sleep(1)                                   # wait 1 second, be polite
    return json.loads(file.read_text(encoding="utf-8"))

def get_prices():
    """Get the day-ahead price for every hour of the year, in EUR/MWh."""
    start = pd.Timestamp(f"{config.YEAR}-01-01", tz=config.TIMEZONE)
    end = pd.Timestamp(f"{config.YEAR + 1}-01-01", tz=config.TIMEZONE)
    weeks = download(f"{SMARD_URL}/index_hour.json", RAW / "smard-weeks.json")["timestamps"]

    rows = []
    for week in weeks:
        monday = pd.Timestamp(week, unit="ms", tz="UTC").tz_convert(config.TIMEZONE)
        if start - pd.Timedelta(days=7) < monday < end:
            url = f"{SMARD_URL}/4169_DE-LU_hour_{week}.json"
            file = RAW / f"smard-prices-{monday:%Y-%m-%d}.json"
            rows += download(url, file)["series"]


    prices = pd.DataFrame(rows, columns=["time", "price_eur_mwh"])  # table with two columns
    prices["time"] = pd.to_datetime(prices["time"], unit="ms", utc=True).dt.tz_convert(config.TIMEZONE) # turns time into German time
    return prices[(prices["time"] >= start) & (prices["time"] < end)]  # only 2025 


if __name__ == "__main__":
    prices = get_prices()
    prices.to_csv(PROCESSED / f"prices-{config.YEAR}.csv", index=False)
    print("Hours:        ", len(prices))
    print("Missing:      ", prices["price_eur_mwh"].isna().sum())
    print("Average price:", round(prices["price_eur_mwh"].mean(), 2), "EUR/MWh")
    print("Lowest price: ", prices["price_eur_mwh"].min(), "EUR/MWh")
    print("Highest price:", prices["price_eur_mwh"].max(), "EUR/MWh")


            