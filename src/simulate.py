"""Simulate the home hour by hour and calculate the cost of one year."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   
sys.path.append(str(ROOT))                      
import config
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

def yearly_cost(result, tariff, solar):
    """Add up everything the home pays in one year, in EUR."""
    power = (result["buy_kwh"] * result[tariff]).sum() / 100            # ct -> EUR
    earned = (result["sell_kwh"] * result["feed_in_ct"]).sum() / 100    # money for sold solar power
    meter = config.METER_PV_EUR if solar else config.METER_NO_PV_EUR
    fees = config.SUPPLIER_FEE_EUR + config.GRID_BASE_FEE_EUR + meter
    return power + fees - earned

if __name__ == "__main__":
    table = get_table()
    a = no_battery(table, solar=False)
    b = no_battery(table, solar=True)

    print("A fixed, no solar:  ", round(yearly_cost(a, "fixed_ct", solar=False), 2), "EUR")
    print("B fixed, solar:     ", round(yearly_cost(b, "fixed_ct", solar=True), 2), "EUR")
    print("F dynamic, solar:   ", round(yearly_cost(b, "dynamic_ct", solar=True), 2), "EUR")
    print("Solar home buys:", round(b["buy_kwh"].sum()), "kWh | sells:", round(b["sell_kwh"].sum()), "kWh")