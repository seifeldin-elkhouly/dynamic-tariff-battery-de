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


if __name__ == "__main__":
    prices = read_table("prices")
    price_by_hour(prices)
    price_by_month(prices)
    negative_hours(pd.read_csv(PROCESSED / "negative-hours.csv"))



