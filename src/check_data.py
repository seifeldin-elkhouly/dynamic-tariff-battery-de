"""Check the three clean tables before we use them."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent   
sys.path.append(str(ROOT))                      
import config

PROCESSED = ROOT / "data" / "processed"         
errors = []                                     # we collect all problems here

def check(text, passed):
    """Show OK or ERROR for one test."""
    if passed:
        print("OK    ", text)
    else:
        print("ERROR ", text)
        errors.append(text)

def read_table(name):
    """Read one clean table and turn the text back into German time."""
    table = pd.read_csv(PROCESSED / f"{name}-{config.YEAR}.csv")
    table["time"] = pd.to_datetime(table["time"], utc=True).dt.tz_convert(config.TIMEZONE)
    return table

def check_hours(name, table):
    """Test the hours of one table."""
    start = pd.Timestamp(f"{config.YEAR}-01-01", tz=config.TIMEZONE)
    end = pd.Timestamp(f"{config.YEAR + 1}-01-01", tz=config.TIMEZONE)
    all_hours = pd.date_range(start, end, freq="1h", inclusive="left")  
    steps = table["time"].diff().dropna()                                # time from row to row
    hours_per_day = table["time"].dt.date.value_counts()                 # rows for each day
    
    check(f"{name}: {len(all_hours)} hours", len(table) == len(all_hours))
    check(f"{name}: starts and ends right", table["time"].min() == start and table["time"].max() == all_hours[-1])
    check(f"{name}: no empty values", table.isna().sum().sum() == 0)
    check(f"{name}: no double hours", not table["time"].duplicated().any())
    check(f"{name}: no gaps", (steps == pd.Timedelta(hours=1)).all())
    check(f"{name}: one day with 23 hours (March)", (hours_per_day == 23).sum() == 1)
    check(f"{name}: one day with 25 hours (October)", (hours_per_day == 25).sum() == 1)


if __name__ == "__main__":
    prices = read_table("prices")
    pv = read_table("pv")
    load = read_table("load")
    solar = read_table("solar-germany")

    check_hours("prices", prices)
    check_hours("pv", pv)
    check_hours("load", load)
    check_hours("solar", solar)

    price = prices["price_eur_mwh"]
    night = pv["time"].dt.hour.isin([23, 0, 1, 2, 3])
    check("prices: average is the official one", round(price.mean(), 2) == config.OFFICIAL_AVERAGE_PRICE)
    check("prices: negative hours are the official number", (price < 0).sum() == config.OFFICIAL_NEGATIVE_HOURS)
    check("pv: no power at night", pv.loc[night, "pv_kwh"].sum() == 0)
    check("pv: never below 0 or above the roof size", pv["pv_kwh"].between(0, config.PV_SIZE_KWP).all())
    check("load: always above 0", (load["load_kwh"] > 0).all())
    check("load: year adds up to config.py", round(load["load_kwh"].sum()) == config.YEARLY_LOAD_KWH)
    print()
    if errors:
        print("Problems found:", len(errors))
    else:
        print("All checks passed.")    
   