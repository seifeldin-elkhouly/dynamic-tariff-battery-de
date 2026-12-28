# dynamic-tariff-battery-de
Home battery + PV savings on a dynamic vs. fixed tariff in Germany, using real day-ahead prices


## Get the data

The price table is not stored in this repo. This command downloads it:
`python src/get_data.py`

## Data credits

- Electricity prices 2025: Bundesnetzagentur | SMARD.de, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: hourly prices for 2025 joined into one table.
- Sunshine and air temperature 2025: [Weather data by Open-Meteo.com](https://open-meteo.com/), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: moved to the start of each hour and turned into PV output.
- Satellite data (SARAH-3): copyright (2025) EUMETSAT, from the Satellite Application Facility on Climate Monitoring (CM SAF), [DOI 10.5676/EUM_SAF_CM/SARAH/V003](https://doi.org/10.5676/EUM_SAF_CM/SARAH/V003).

- Household load: BDEW standard load profile H25, through [demandlib](https://github.com/oemof/demandlib) by the oemof developer group (MIT licence). Changes: averaged to hours and scaled to 3,800 kWh per year.