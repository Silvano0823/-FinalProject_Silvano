
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Locate dataset and output folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "0-id_114.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "visualizations")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Convert timestamps
df["timestamp"] = pd.to_datetime(
    df["original index"],
    unit="s",
    utc=True
).dt.tz_convert("Australia/Canberra")

# Classify battery operating modes
# Positive = Charging
# Negative = Discharging
df["battery_mode"] = np.select(
    [
        df["battery power (kW)"] > 0,
        df["battery power (kW)"] < 0
    ],
    [
        "Charging",
        "Discharging"
    ],
    default="Idle"
)

# Calculate State of Charge percentage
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

# Dataset overview
print("===== DATASET OVERVIEW =====")
print("Total observations:", len(df))
print("Peak-load threshold:", round(peak_threshold, 4), "kW")

print("\n===== BATTERY OPERATING MODES =====")
print(df["battery_mode"].value_counts())

# Overall statistics
print("\n===== OVERALL STATISTICS =====")

print(
    df[[
        "load power (kW)",
        "solar power (kW)",
        "battery power (kW)",
        "SoC (%)"
    ]].describe().round(3)
)

# Battery mode comparison
print("\n===== BATTERY MODE COMPARISON =====")

mode_comparison = df.groupby("battery_mode").agg(
    average_load=("load power (kW)", "mean"),
    average_battery_power=("battery power (kW)", "mean"),
    average_soc=("SoC (%)", "mean"),
    observations=("battery power (kW)", "count")
).round(3)

print(mode_comparison)

# Load category comparison
print("\n===== LOAD CATEGORY COMPARISON =====")

load_comparison = df.groupby("load_category").agg(
    average_load=("load power (kW)", "mean"),
    average_battery_power=("battery power (kW)", "mean"),
    average_soc=("SoC (%)", "mean"),
    observations=("battery power (kW)", "count")
).round(3)

print(load_comparison)

# Visualization 1: Average Household Load by Battery Mode
mode_load = df.groupby("battery_mode")[
    "load power (kW)"
].mean()

plt.figure(figsize=(9, 5))
mode_load.plot(kind="bar")
plt.title("Average Household Load by Battery Operating Mode")
plt.xlabel("Battery Operating Mode")
plt.ylabel("Average Load (kW)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "average_load_by_battery_mode.png"),
    dpi=300
)
plt.close()

# Visualization 2: Average Battery Power by Load Category
load_battery = df.groupby("load_category")[
    "battery power (kW)"
].mean()

plt.figure(figsize=(9, 5))
load_battery.plot(kind="bar")
plt.title("Average Battery Power by Load Category")
plt.xlabel("Load Category")
plt.ylabel("Average Battery Power (kW)")
plt.axhline(y=0, linestyle="--")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "average_battery_power_by_load.png"),
    dpi=300
)
plt.close()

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
    os.path.join(OUTPUT_DIR, "monthly_average_soc.png"),
    dpi=300
)
plt.close()

print("\n===== VISUALIZATION RESULTS =====")
print("All three visualizations successfully generated!")
print("Output folder:", OUTPUT_DIR)
