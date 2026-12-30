"""Draw the charts about the electricity market."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent   
sys.path.append(str(ROOT))                      
import config
from check_data import PROCESSED, read_table              

FIGURES = ROOT / "figures"                     
FIGURES.mkdir(exist_ok=True)

BLUE = "#257de0"                                # Data
GREY = "#666666"                                # Extra lines and notes

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

def start_chart(title, x_label, y_label):
    """Start an empty chart with a title and names for both axes."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.grid(axis="y", color="#e5e5e5")            
    ax.set_axisbelow(True)                          
    ax.spines[["top", "right"]].set_visible(False) 
    return fig, ax

def save_chart(fig, name):
    """Add the data source and save the chart as a picture."""
    fig.tight_layout(rect=(0, 0.04, 1, 1))         
    fig.text(0.01, 0.01, "Data: Bundesnetzagentur | SMARD.de, CC BY 4.0", color=GREY, fontsize=8)
    fig.savefig(FIGURES / name, dpi=150)
    plt.close(fig)
    print("Saved:", name)



def price_by_hour(prices):
    """Chart 1: the average price for each hour of the day."""
    hour = prices["time"].dt.hour                                   
    average = prices["price_eur_mwh"].groupby(hour).mean() / 10     # EUR/MWh -> ct/kWh
    all_day = prices["price_eur_mwh"].mean() / 10                   # average of the whole year

    fig, ax = start_chart(f"Average market price by hour of the day, {config.YEAR}", "Start of the hour", "ct per kWh")
    ax.axhline(all_day, color=GREY, linewidth=1.5, linestyle="--")
    ax.text(0, all_day + 0.2, f"Average {all_day:.1f} ct", color=GREY)
    ax.plot(average.index, average, color=BLUE, linewidth=2)

    low = average.idxmin()                                          # the cheapest hour
    high = average.idxmax()                                         # the most expensive hour
    ax.plot([low, high], [average[low], average[high]], "o", color=BLUE, markersize=8)
    ax.text(low, average[low] - 1, f"{average[low]:.1f} ct at {low}:00", ha="center")
    ax.text(high, average[high] + 0.5, f"{average[high]:.1f} ct at {high}:00", ha="center")

    ax.set_ylim(0, average.max() + 2)
    ax.set_xticks(range(0, 24, 3), [f"{h}:00" for h in range(0, 24, 3)])
    save_chart(fig, "price-by-hour.png")



def price_by_month(prices):
    """Chart 2: the average price for each month."""
    month = prices["time"].dt.month                                 
    average = prices["price_eur_mwh"].groupby(month).mean() / 10    # EUR/MWh -> ct/kWh
    all_year = prices["price_eur_mwh"].mean() / 10                  # average of the whole year

    fig, ax = start_chart(f"Average market price by month, {config.YEAR}", "Month", "ct per kWh")
    ax.bar(average.index, average, width=0.4, color=BLUE)
    ax.axhline(all_year, color=GREY, linewidth=1.5, linestyle="--")
    ax.text(5.5, all_year + 0.2, f"Average {all_year:.1f} ct", color=GREY, ha="center")

    low = average.idxmin()                                          # the cheapest month
    high = average.idxmax()                                         # the most expensive month
    for m in [low, high]:
        ax.text(m, average[m] + 0.2, f"{average[m]:.1f} ct", ha="center")

    ax.set_ylim(0, average.max() + 2)
    ax.set_xticks(range(1, 13), MONTHS)
    save_chart(fig, "price-by-month.png")

def negative_hours(table):
    """Chart 3: the hours with a price below 0 for each year."""
    hours = table.set_index("year")["negative_hours"]               

    fig, ax = start_chart("Hours with a negative market price", "Year", "Hours per year")
    ax.bar(hours.index, hours, width=0.25, color=BLUE)

    for year in [hours.idxmin(), hours.idxmax()]:                   
        ax.text(year, hours[year] + 4, f"{hours[year]} hours", ha="center")

    ax.set_ylim(0, hours.max() + 60)
    ax.set_xticks(hours.index)
    save_chart(fig, "negative-hours.png")

def price_by_solar(prices, solar):
    """Chart 4: the average price for different amounts of solar power in Germany."""
    both = prices.merge(solar, on="time")                           # one table: price and solar power
    limits = [0, 10, 20, 30, 40, 60]                                # GW
    names = ["0-10", "10-20", "20-30", "30-40", "over 40"]
    group = pd.cut(both["solar_gw"], limits, labels=names, include_lowest=True)     
    average = both["price_eur_mwh"].groupby(group, observed=True).mean() / 10       # EUR/MWh -> ct/kWh

    fig, ax = start_chart(f"Average market price by solar power, {config.YEAR}", "Solar power in Germany (GW)", "ct per kWh")
    ax.bar(names, average, width=0.2, color=BLUE)
    ax.axhline(0, color=GREY, linewidth=1)                          
    ax.text(0, average.iloc[0] + 0.2, f"{average.iloc[0]:.1f} ct", ha="center")                 # first bar
    ax.text(4, average.iloc[-1] - 0.2, f"{average.iloc[-1]:.1f} ct", ha="center", va="top")     # last bar
    ax.set_ylim(-2, average.max() + 2)
    save_chart(fig, "price-by-solar.png")

    sunny = both[both["solar_gw"] > 40]                            
    share = (sunny["price_eur_mwh"] < 0).mean() * 100               # how many of them are below 0, in %
    print("Hours over 40 GW:", len(sunny), "| negative price:", round(share), "%")

if __name__ == "__main__":
    prices = read_table("prices")
    price_by_hour(prices)
    price_by_month(prices)
    negative_hours(pd.read_csv(PROCESSED / "negative-hours.csv"))
    price_by_solar(prices, read_table("solar-germany"))



