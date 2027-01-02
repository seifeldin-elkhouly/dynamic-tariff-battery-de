"""Simulate the home hour by hour and calculate the cost of one year."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   
sys.path.append(str(ROOT))                      
import config

from check_data import check                    # shows OK or ERROR
from prepare import get_table                   

def no_battery(table, solar):
    """Calculate how much power the home buys and sells in every hour."""
    result = table.copy()                                     
    if not solar:
        result["pv_kwh"] = 0                                    # case A has no solar roof

    rest = result["load_kwh"] - result["pv_kwh"]             
    result["buy_kwh"] = rest.clip(lower=0)                      # above 0: buy it from the grid
    result["sell_kwh"] = (-rest).clip(lower=0)                  # below 0: too much solar power, sell it
    return result

def find_wait_hours(table):
    """Find the hours when the battery should wait, because a negative price comes later that day."""
    negative = table["market_ct"] < 0
    day = table["time"].dt.date
    last = table["time"].where(negative).groupby(day).transform("max")      # last negative hour of each day
    return ~negative & (table["time"] < last)                               # not negative now, but later today

def with_battery(table, smart=False):
    """Store extra solar power and use it later in the home."""
    result = no_battery(table, solar=True)                      # start with the home without a battery
    level = 0                                                   # the battery is empty on 1 January
    rows = []
    wait = find_wait_hours(table) if smart else [False] * len(table)        # the simple battery never waits
    for buy, sell, wait_now in zip(result["buy_kwh"], result["sell_kwh"], wait):
        space = (config.BATTERY_KWH - level) / config.BATTERY_EFFICIENCY    # how much it can still take
        charge = min(sell, config.BATTERY_KW, space)                        # extra solar power goes in
        if wait_now:
            charge = 0                                                      # sell now, charge later
        use = min(buy, config.BATTERY_KW, level)                            # the home takes power out
        level = level + charge * config.BATTERY_EFFICIENCY - use            # 10 % is lost when charging
        rows.append([charge, use, level])

    result[["charge_kwh", "use_kwh", "level_kwh"]] = rows
    result["buy_kwh"] = result["buy_kwh"] - result["use_kwh"]               
    result["sell_kwh"] = result["sell_kwh"] - result["charge_kwh"]          
    return result

def check_battery(name, result):
    """Test every hour: does the power add up, and is the battery inside its limits?"""
    power_in = result["pv_kwh"] + result["buy_kwh"] + result["use_kwh"]
    power_out = result["load_kwh"] + result["sell_kwh"] + result["charge_kwh"]
    check(f"{name}: power in = power out in every hour", (power_in - power_out).abs().max() < 0.000001)
    check(f"{name}: battery between 0 and {config.BATTERY_KWH} kWh", result["level_kwh"].between(0, config.BATTERY_KWH + 0.000001).all())
    check(f"{name}: never buys or sells less than 0", (result[["buy_kwh", "sell_kwh"]] >= 0).all().all())

def yearly_cost(result, tariff, solar, battery=False):
    """Add up everything the home pays in one year, in EUR."""
    power = (result["buy_kwh"] * result[tariff]).sum() / 100            # ct -> EUR
    earned = (result["sell_kwh"] * result["feed_in_ct"]).sum() / 100    # money for sold solar power
    meter = config.METER_PV_EUR if solar else config.METER_NO_PV_EUR
    fees = config.SUPPLIER_FEE_EUR + config.GRID_BASE_FEE_EUR + meter
    discount = 0
    if battery:                                                         # grid fee discount, only with a battery
        grid_fee = result["buy_kwh"].sum() * config.GRID_FEE_CT * (1 + config.VAT) / 100 + config.GRID_BASE_FEE_EUR
        discount = min(config.MODUL_1_EUR, grid_fee)                    # never more than the grid fees
    return power + fees - earned - discount

if __name__ == "__main__":
    table = get_table()
    a = no_battery(table, solar=False)
    b = no_battery(table, solar=True)

    print("A fixed, no solar:  ", round(yearly_cost(a, "fixed_ct", solar=False), 2), "EUR")
    print("B fixed, solar:     ", round(yearly_cost(b, "fixed_ct", solar=True), 2), "EUR")
    print("F dynamic, solar:   ", round(yearly_cost(b, "dynamic_ct", solar=True), 2), "EUR")
    print("Solar home buys:", round(b["buy_kwh"].sum()), "kWh | sells:", round(b["sell_kwh"].sum()), "kWh")
    c = with_battery(table)
    check_battery("C", c)
    print("C fixed, battery:   ", round(yearly_cost(c, "fixed_ct", solar=True, battery=True), 2), "EUR")
    print("Battery home buys:", round(c["buy_kwh"].sum()), "kWh | sells:", round(c["sell_kwh"].sum()), "kWh")
    print("Battery: charged", round(c["charge_kwh"].sum()), "kWh | used", round(c["use_kwh"].sum()), "kWh")
    d = with_battery(table, smart=True)
    check_battery("D", d)
    print("D dynamic, smart battery:   ", round(yearly_cost(d, "dynamic_ct", solar=True, battery=True), 2), "EUR")
    print("  dynamic, simple battery:  ", round(yearly_cost(c, "dynamic_ct", solar=True, battery=True), 2), "EUR")
    print("  fixed, smart battery:     ", round(yearly_cost(d, "fixed_ct", solar=True, battery=True), 2), "EUR")
    print("Smart battery buys:", round(d["buy_kwh"].sum()), "kWh | sells:", round(d["sell_kwh"].sum()), "kWh")