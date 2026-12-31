"""Put all data into one table with one row for each hour."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent  
sys.path.append(str(ROOT))                      
import config
from check_data import read_table               

def get_table():
    """Get price, solar power and home use for every hour in one table."""
    table = read_table("prices").merge(read_table("pv"), on="time").merge(read_table("load"), on="time")
    table["market_ct"] = table["price_eur_mwh"] / 10                

    extra = config.DYNAMIC_MARKUP_CT + config.GRID_AND_TAX_CT       # supplier, grid fees and taxes
    table["fixed_ct"] = config.FIXED_PRICE_CT                       # the same in every hour
    table["dynamic_ct"] = (table["market_ct"] + extra) * (1 + config.VAT)

    table["feed_in_ct"] = config.FEED_IN_CT                         # pay for solar power sent to the grid
    if config.NO_PAY_AT_NEGATIVE_PRICE:
        table.loc[table["market_ct"] < 0, "feed_in_ct"] = 0         # no pay when the price is negative

    return table[["time", "load_kwh", "pv_kwh", "market_ct", "fixed_ct", "dynamic_ct", "feed_in_ct"]]

if __name__ == "__main__":
    table = get_table()
    print("Hours:", len(table), "| empty values:", table.isna().sum().sum())
    print("Average fixed price:  ", round(table["fixed_ct"].mean(), 2), "ct/kWh")
    print("Average dynamic price:", round(table["dynamic_ct"].mean(), 2), "ct/kWh")
    print("Hours without feed-in pay:", (table["feed_in_ct"] == 0).sum())

    for hour in ["2025-01-20 17:00", "2025-05-11 13:00"]:           # the highest and the lowest price
        row = table[table["time"] == pd.Timestamp(hour, tz=config.TIMEZONE)].iloc[0]
        print()
        print(row.to_string())