# dynamic-tariff-battery-de
Home battery + PV savings on a dynamic vs. fixed tariff in Germany, using real day-ahead prices

## Market analysis

### Price by hour of the day
![Average market price by hour of the day in 2025](figures/price-by-hour.png)

In 2025, power was cheapest at 13:00 (4.6 ct/kWh on average) and most expensive at 19:00 (13.6 ct/kWh). At midday, solar panels produce a lot of cheap power. In the evening there is little or no sun, so more expensive power plants have to run. A battery can use this difference: charge at midday and use the power in the evening.

### Price by month
![Average market price by month in 2025](figures/price-by-month.png)

In 2025, power was cheapest in June (6.4 ct/kWh on average) and most expensive in February (12.9 ct/kWh). In summer there is more solar power, and people use less. In winter the days are short and people use more, so more expensive power plants have to run. Wind matters too: February had more sun than January, but much less wind (SMARD data).

### Hours with a negative price
![Hours with a negative market price from 2019 to 2025](figures/negative-hours.png)

The number of hours with a market price below 0 fell to 69 in 2022, when power was very expensive, and rose to 573 in 2025. That is 6.5 % of the year. Homes still pay grid fees and taxes on top, so power is cheaper in these hours, but almost never free.

### Price and solar power
![Average market price by solar power in Germany in 2025](figures/price-by-solar.png)

The more solar power Germany makes, the lower the market price. Below 10 GW, the average price was 10.6 ct/kWh. Above 40 GW, it was -0.5 ct/kWh, and the price was negative in 57 % of these hours. Solar power is not the only reason: wind and power use matter too.


## Get the data
The price table is not stored in this repo. This command downloads it:
`python src/get_data.py`

## Data credits
- Electricity prices 2019 to 2025: Bundesnetzagentur | SMARD.de, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: hourly prices for 2025 joined into one table, and hours with a negative price counted for each year.
- Solar power in Germany 2025: Bundesnetzagentur | SMARD.de, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: hourly values for 2025 joined into one table and changed to GW.
- Sunshine and air temperature 2025: [Weather data by Open-Meteo.com](https://open-meteo.com/), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: moved to the start of each hour and turned into PV output.
- Satellite data (SARAH-3): copyright (2025) EUMETSAT, from the Satellite Application Facility on Climate Monitoring (CM SAF), [DOI 10.5676/EUM_SAF_CM/SARAH/V003](https://doi.org/10.5676/EUM_SAF_CM/SARAH/V003).
- Household load: BDEW standard load profile H25, through [demandlib](https://github.com/oemof/demandlib) by the oemof developer group (MIT licence). Changes: averaged to hours and scaled to 3,800 kWh per year.



