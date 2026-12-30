"""Download the data for the project and save it as clean CSV files."""

import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from demandlib.bdew import H25

ROOT = Path(__file__).resolve().parent.parent   # the project folder
sys.path.append(str(ROOT))                      # so Python finds config.py
import config

RAW = ROOT / "data" / "raw"                     # original downloads
PROCESSED = ROOT / "data" / "processed"         # clean tables
RAW.mkdir(parents=True, exist_ok=True)          # create the folder if it is missing
PROCESSED.mkdir(parents=True, exist_ok=True)

SMARD_URL = "https://www.smard.de/app/chart_data"              # prices and solar power
SUN_URL = "https://satellite-api.open-meteo.com/v1/archive"    # sunshine, from satellites
AIR_URL = "https://archive-api.open-meteo.com/v1/archive"      # air temperature

def download(url, file):
    """Download a file once. Next time, use the saved copy."""
    if not file.exists():
        answer = requests.get(url, timeout=30)          # ask the website
        answer.raise_for_status()                       # stop if there is an error
        file.write_text(answer.text, encoding="utf-8")  # save the original
        time.sleep(1)                                   # wait 1 second, be polite
    return json.loads(file.read_text(encoding="utf-8"))

def get_smard(name, number, region, year):
    """Get one kind of SMARD data for every hour of one year."""
    start = pd.Timestamp(f"{year}-01-01", tz=config.TIMEZONE)
    end = pd.Timestamp(f"{year + 1}-01-01", tz=config.TIMEZONE)
    url = f"{SMARD_URL}/{number}/{region}"
    weeks = download(f"{url}/index_hour.json", RAW / f"smard-weeks-{name}.json")["timestamps"]

    rows = []
    for week in weeks:
        monday = pd.Timestamp(week, unit="ms", tz="UTC").tz_convert(config.TIMEZONE)
        if start - pd.Timedelta(days=7) < monday < end:
            file = RAW / f"smard-{name}-{monday:%Y-%m-%d}.json"
            rows += download(f"{url}/{number}_{region}_hour_{week}.json", file)["series"]

    table = pd.DataFrame(rows, columns=["time", "value"])
    table["time"] = pd.to_datetime(table["time"], unit="ms", utc=True).dt.tz_convert(config.TIMEZONE)  
    return table[(table["time"] >= start) & (table["time"] < end)]                                      # only this year

def get_prices(year):
    """Get the day-ahead price for every hour of one year, in EUR/MWh."""
    table = get_smard("prices", 4169, "DE-LU", year)        # 4169 = day-ahead price
    return table.rename(columns={"value": "price_eur_mwh"})

def get_solar(year):
    """Get the solar power of all of Germany for every hour of one year, in GW."""
    table = get_smard("solar", 4068, "DE", year)            # 4068 = solar power
    table["value"] = (table["value"] / 1000).round(3)       # MWh in one hour -> GW
    return table.rename(columns={"value": "solar_gw"})

def get_negative_hours():
    """Count the hours with a price below 0 for each year."""
    rows = []
    for year in range(config.FIRST_YEAR, config.YEAR + 1):     
        prices = get_prices(year)
        negative = (prices["price_eur_mwh"] < 0).sum()          # how many prices are below 0?
        missing = prices["price_eur_mwh"].isna().sum()          
        print(year, "| hours:", len(prices), "| missing:", missing, "| negative:", negative)
        rows.append([year, negative])
    return pd.DataFrame(rows, columns=["year", "negative_hours"])


def get_pv():
    """Get the PV output for every hour of the year, in kWh."""
    place = f"latitude={config.LATITUDE}&longitude={config.LONGITUDE}&timezone=GMT"
    dates = f"start_date={config.PV_YEAR}-01-01&end_date={config.PV_YEAR}-12-31"
    roof = f"tilt={config.PV_TILT_DEG}&azimuth={config.PV_AZIMUTH_DEG}"

    sun_url = f"{SUN_URL}?{place}&{dates}&{roof}&hourly=global_tilted_irradiance&models={config.PV_SUN_DATA}"
    air_url = f"{AIR_URL}?{place}&{dates}&hourly=temperature_2m"
    sun_file = RAW / f"sun-{config.PV_YEAR}-tilt{config.PV_TILT_DEG}-azimuth{config.PV_AZIMUTH_DEG}.json"
    air_file = RAW / f"air-{config.PV_YEAR}.json"
    sun = download(sun_url, sun_file)["hourly"]
    air = download(air_url, air_file)["hourly"]

    pv = pd.DataFrame({
        "time": sun["time"],
        "sun_w_m2": sun["global_tilted_irradiance"],   # sunshine on the roof
        "air_c": air["temperature_2m"],                # air temperature
    })
    pv["time"] = pd.to_datetime(pv["time"], utc=True) - pd.Timedelta(hours=1)   # end of hour -> start of hour
    pv["time"] = pv["time"].dt.tz_convert(config.TIMEZONE)                      # German time

    panel_c = pv["air_c"] + config.PV_HEAT_PER_SUN * pv["sun_w_m2"]   # 1. how warm is the panel?
    heat = 1 - config.PV_LOSS_PER_DEGREE * (panel_c - 25)             # 2. warm panels make less power
    losses = 1 - config.PV_LOSS_PERCENT / 100                         #    cables, inverter, dirt
    pv["pv_kwh"] = config.PV_SIZE_KWP * pv["sun_w_m2"] / 1000 * heat * losses   # 3. power
    pv["pv_kwh"] = pv["pv_kwh"].round(3)                              #    3 decimals are enough
    return pv

def get_load():
    """Get the household use for every hour of the year, in kWh."""
    start = pd.Timestamp(f"{config.YEAR}-01-01", tz=config.TIMEZONE)
    end = pd.Timestamp(f"{config.YEAR + 1}-01-01", tz=config.TIMEZONE)
    quarters = pd.date_range(start, end, freq="15min", inclusive="left")   # every 15 minutes of the year
    holidays = [pd.Timestamp(day).date() for day in config.HOLIDAYS]       # text -> real dates

    profile = H25(quarters, holidays=holidays)              # typical household, only the shape
    hours = profile.resample("1h").mean()                   # 4 quarter-hours -> 1 hour
    load = hours / hours.sum() * config.YEARLY_LOAD_KWH     # make the year add up to 3,800 kWh
    return pd.DataFrame({"time": load.index, "load_kwh": load.values.round(4)})


if __name__ == "__main__":
    prices = get_prices(config.YEAR)
    prices.to_csv(PROCESSED / f"prices-{config.YEAR}.csv", index=False)
    print("Hours:        ", len(prices))
    print("Missing:      ", prices["price_eur_mwh"].isna().sum())
    print("Average price:", round(prices["price_eur_mwh"].mean(), 2), "EUR/MWh")
    print("Lowest price: ", prices["price_eur_mwh"].min(), "EUR/MWh")
    print("Highest price:", prices["price_eur_mwh"].max(), "EUR/MWh")
    pv = get_pv()
    pv.to_csv(PROCESSED / f"pv-{config.PV_YEAR}.csv", index=False)
    print("PV hours:     ", len(pv))
    print("PV missing:   ", pv["pv_kwh"].isna().sum())
    print("PV per year:  ", round(pv["pv_kwh"].sum()), "kWh")
    print("Best hour:    ", round(pv["pv_kwh"].max(), 1), "kWh")
    load = get_load()
    load.to_csv(PROCESSED / f"load-{config.YEAR}.csv", index=False)
    print("Load hours:   ", len(load))
    print("Load missing: ", load["load_kwh"].isna().sum())
    print("Load per year:", round(load["load_kwh"].sum()), "kWh")
    print("Lowest hour:  ", round(load["load_kwh"].min(), 2), "kWh")
    print("Highest hour: ", round(load["load_kwh"].max(), 2), "kWh")
    negative = get_negative_hours()
    negative.to_csv(PROCESSED / "negative-hours.csv", index=False)
    solar = get_solar(config.YEAR)
    solar.to_csv(PROCESSED / f"solar-germany-{config.YEAR}.csv", index=False)
    print("Solar hours:  ", len(solar))
    print("Solar missing:", solar["solar_gw"].isna().sum())
    print("Solar per year:", round(solar["solar_gw"].sum() / 1000, 1), "TWh")
    print("Highest solar:", round(solar["solar_gw"].max(), 1), "GW") 