
import pandas as pd
import numpy as np
import os

# Load the engineering dataset
DATA_PATH = "data/0-id_114.csv"

df = pd.read_csv(DATA_PATH)

# Convert Unix timestamps into readable dates
df["timestamp"] = pd.to_datetime(
    df["original index"],
    unit="s",
    utc=True
).dt.tz_convert("Australia/Canberra")

# Classify battery operating modes
df["battery_mode"] = np.select(
    [
        df["battery power (kW)"] > 0,
        df["battery power (kW)"] < 0
    ],
    [
        "Discharging",
        "Charging"
    ],
    default="Idle"
)

# Calculate battery state of charge percentage
df["SoC (%)"] = (
    df["battery SoC (kWh)"] /
    df["battery capacity (kWh)"]
) * 100

# Classify normal and peak-load observations
peak_threshold = df["load power (kW)"].quantile(0.75)

df["load_category"] = np.where(
    df["load power (kW)"] >= peak_threshold,
    "Peak Load",
    "Normal Load"
)

print("Dataset successfully loaded and prepared!")
print("Total observations:", len(df))
print("Peak-load threshold:", round(peak_threshold, 4), "kW")
print("\nBattery operating modes:")
print(df["battery_mode"].value_counts())

# Generate research statistics
print("\n===== OVERALL STATISTICS =====")

print(
    df[[
        "load power (kW)",
        "solar power (kW)",
        "battery power (kW)",
        "SoC (%)"
    ]].describe().round(3)
)

print("\n===== BATTERY MODE COMPARISON =====")

mode_comparison = df.groupby("battery_mode").agg(
    average_load=("load power (kW)", "mean"),
    average_battery_power=("battery power (kW)", "mean"),
    average_soc=("SoC (%)", "mean"),
    observations=("battery power (kW)", "count")
).round(3)

print(mode_comparison)

print("\n===== LOAD CATEGORY COMPARISON =====")

load_comparison = df.groupby("load_category").agg(
    average_load=("load power (kW)", "mean"),
    average_battery_power=("battery power (kW)", "mean"),
    average_soc=("SoC (%)", "mean"),
    observations=("load power (kW)", "count")
).round(3)

print(load_comparison)
print(df["battery_mode"].value_counts())

import matplotlib.pyplot as plt

# Create visualization folder if it does not exist
os.makedirs("visualizations", exist_ok=True)

# Calculate average load by battery mode
mode_load = df.groupby("battery_mode")[
    "load power (kW)"
].mean()

# Create bar chart
plt.figure(figsize=(9, 5))
mode_load.plot(kind="bar")

plt.title("Average Household Load by Battery Operating Mode")
plt.xlabel("Battery Operating Mode")
plt.ylabel("Average Load (kW)")
plt.xticks(rotation=0)
plt.tight_layout()

# Save visualization
plt.savefig(
    "visualizations/average_load_by_battery_mode.png",
    dpi=300
)

plt.close()

print("\nFirst visualization successfully generated!")

# Visualization 2: Average Battery Power by Load Category

load_battery = df.groupby("load_category")[
    "battery power (kW)"
].mean()

plt.figure(figsize=(9, 5))
load_battery.plot(kind="bar")

plt.title("Average Battery Power by Load Category")
plt.xlabel("Load Category")
plt.ylabel("Average Battery Power (kW)")
plt.xticks(rotation=0)
plt.axhline(y=0, linestyle="--")
plt.tight_layout()

plt.savefig(
    "visualizations/average_battery_power_by_load.png",
    dpi=300
)

plt.close()

print("Second visualization successfully generated!")

# Visualization 3: Monthly Average Battery State of Charge

df["month"] = df["timestamp"].dt.month

monthly_soc = df.groupby("month")["SoC (%)"].mean()

plt.figure(figsize=(10, 5))
monthly_soc.plot(kind="line", marker="o")

plt.title("Monthly Average Battery State of Charge (2018)")
plt.xlabel("Month")
plt.ylabel("Average State of Charge (%)")
plt.xticks(range(1, 13))
plt.ylim(0, 100)
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "visualizations/monthly_average_soc.png",
    dpi=300
)

plt.close()

print("Third visualization successfully generated!")
