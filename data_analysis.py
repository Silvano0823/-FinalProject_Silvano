
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Locate dataset and output folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "0-id_114.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "visualizations")
STATIC_IMAGE_DIR = os.path.join(BASE_DIR, "static", "images")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(STATIC_IMAGE_DIR, exist_ok=True)


def save_visualization(filename):
    """Save each graph in both output folders."""
    plt.savefig(
        os.path.join(OUTPUT_DIR, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.savefig(
        os.path.join(STATIC_IMAGE_DIR, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()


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
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

save_visualization("average_load_by_battery_mode.png")



# Visualization 2: Household Load vs Battery Power
plt.figure(figsize=(10, 6))

# Select a representative sample for clearer visualization
plot_data = df.sample(
    n=min(5000, len(df)),
    random_state=42
)

plt.scatter(
    plot_data["load power (kW)"],
    plot_data["battery power (kW)"],
    alpha=0.20,
    s=10,
    label="Household observations"
)

# Add a linear trendline
trend = np.polyfit(
    plot_data["load power (kW)"],
    plot_data["battery power (kW)"],
    1
)

trendline = np.poly1d(trend)

x_values = np.linspace(
    plot_data["load power (kW)"].min(),
    plot_data["load power (kW)"].max(),
    100
)

plt.plot(
    x_values,
    trendline(x_values),
    linestyle="--",
    linewidth=2,
    label="Trendline"
)

plt.title("Household Load vs Battery Power")
plt.xlabel("Household Load (kW)")
plt.ylabel("Battery Power (kW)")
plt.axhline(y=0, linestyle=":", alpha=0.6)
plt.grid(True, alpha=0.25)
plt.legend()
plt.tight_layout()

save_visualization("average_battery_power_by_load.png")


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

save_visualization("monthly_average_soc.png")


# Final results
print("\n===== VISUALIZATION RESULTS =====")
print("All three visualizations successfully generated!")
print("Graphs saved in:", OUTPUT_DIR)
print("Flask images saved in:", STATIC_IMAGE_DIR)
