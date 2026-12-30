"""All assumptions of the project in one place."""

# --- Year and location ---
YEAR = 2025                  # price year
PV_YEAR = 2025               # sunshine year, same as the prices
FIRST_YEAR = 2019            # first full year of the German-Luxembourg price zone
TIMEZONE = "Europe/Berlin"
LATITUDE = 50.776            # Aachen centre
LONGITUDE = 6.083

# --- Household ---
YEARLY_LOAD_KWH = 3800       # 4 people, house, no electric water heating (co2online, Stromspiegel)

HOLIDAYS = [                 # NRW 2025: the family uses power like on a Sunday
    "2025-01-01",            # New Year
    "2025-04-18",            # Good Friday
    "2025-04-21",            # Easter Monday
    "2025-05-01",            # Labour Day
    "2025-05-29",            # Ascension Day
    "2025-06-09",            # Whit Monday
    "2025-06-19",            # Corpus Christi
    "2025-10-03",            # German Unity Day
    "2025-11-01",            # All Saints' Day
    "2025-12-25",            # Christmas Day
    "2025-12-26",            # Second Christmas Day
]

# --- PV system ---
PV_SIZE_KWP = 10             # most common size class is 10-11 kW (HTW Berlin 2025)
PV_TILT_DEG = 35             # common gable roof angle
PV_AZIMUTH_DEG = 0           # 0 = south
PV_SUN_DATA = "eumetsat_sarah3"  # satellite data from Open-Meteo
PV_LOSS_PERCENT = 14         # cables, inverter, dirt (PVGIS default)
PV_HEAT_PER_SUN = 0.04       # panel gets 4 °C warmer per 100 W/m2 (PVGIS, roof, light wind)
PV_LOSS_PER_DEGREE = 0.0035  # 0.35 % less power per °C above 25 °C (NREL PVWatts)

# --- Battery ---
BATTERY_KWH = 10             # usable; average new home battery 2025: 10.3 kWh (Battery Charts)
BATTERY_KW = 5               # most common for 10 kWh (HTW Berlin 2024)
BATTERY_EFFICIENCY = 0.90    # assumption: full round trip

# --- Taxes and grid parts, same for both tariffs (net, ct/kWh) ---
VAT = 0.19
GRID_FEE_CT = 11.15          # using the grid (Regionetz 2025, sheet 4)
CONCESSION_FEE_CT = 1.99     # city fee for cables (Regionetz 2025, Aachen)
KWKG_LEVY_CT = 0.277         # heat and power plants (BDEW Oct 2025)
OFFSHORE_LEVY_CT = 0.816     # sea wind connection (BDEW Oct 2025)
STROMNEV_LEVY_CT = 1.558     # factory discounts (BDEW Oct 2025)
ELECTRICITY_TAX_CT = 2.05    # state tax (BDEW Oct 2025)

GRID_AND_TAX_CT = (
    GRID_FEE_CT
    + CONCESSION_FEE_CT
    + KWKG_LEVY_CT
    + OFFSHORE_LEVY_CT
    + STROMNEV_LEVY_CT
    + ELECTRICITY_TAX_CT
)

# --- Supplier fee, same for both tariffs ---
SUPPLIER_FEE_EUR = 5.99 * 12     # gross per year, Tibber 2025

# --- Fixed tariff ---
BDEW_ENERGY_CT = 16.0            # net, includes a base fee (BDEW Oct 2025)
BDEW_LOAD_KWH = 3500             # BDEW spreads the base fee over this load
BASE_FEE_CT = SUPPLIER_FEE_EUR / (1 + VAT) / BDEW_LOAD_KWH * 100
FIXED_ENERGY_CT = BDEW_ENERGY_CT - BASE_FEE_CT
FIXED_PRICE_CT = (FIXED_ENERGY_CT + GRID_AND_TAX_CT) * (1 + VAT)   # gross

# --- Dynamic tariff ---
DYNAMIC_MARKUP_CT = 2.15 / (1 + VAT)   # net, Tibber 2025 (2.15 read as gross)


# --- Fixed yearly costs (gross, EUR per year) ---
GRID_BASE_FEE_EUR = 41.65 * (1 + VAT)  # Regionetz 2025, price sheet 4
MODUL_1_EUR = 179.52                   # Regionetz 2025, price sheet 5a, only with battery
METER_NO_PV_EUR = 25                   # simple digital meter, §32 MsbG
METER_PV_EUR = 50 + 50                 # smart meter + control box, §30 MsbG

# --- Feed-in ---
FEED_IN_CT = 7.94                      # start Feb-Jul 2025, up to 10 kWp
NO_PAY_AT_NEGATIVE_PRICE = True        # §51 EEG, typical later year

# --- Official numbers for 2025, only used to check our data ---
OFFICIAL_AVERAGE_PRICE = 89.32         # EUR/MWh (Bundesnetzagentur, 5 Jan 2026)
OFFICIAL_NEGATIVE_HOURS = 573          # hours with a price below 0 (Bundesnetzagentur, 5 Jan 2026)


# --- Quick check: runs only when you start this file directly ---
if __name__ == "__main__":
    print("Grid and tax parts:", round(GRID_AND_TAX_CT, 3), "ct/kWh net")
    print("Fixed price:       ", round(FIXED_PRICE_CT, 2), "ct/kWh gross")
    print("Dynamic markup:    ", round(DYNAMIC_MARKUP_CT, 2), "ct/kWh net")
    print("Supplier fee:      ", round(SUPPLIER_FEE_EUR, 2), "EUR/year")
    print("Grid base fee:     ", round(GRID_BASE_FEE_EUR, 2), "EUR/year")