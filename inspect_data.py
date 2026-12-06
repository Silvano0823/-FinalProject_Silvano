
import pandas as pd

# Load the engineering dataset
file_path = "data/0-id_114.csv"
df = pd.read_csv(file_path)

# Display basic dataset information
print("===== DATASET OVERVIEW =====")
print("Number of rows:", df.shape[0])
print("Number of columns:", df.shape[1])

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== FIRST 5 ROWS =====")
print(df.head())

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== STATISTICAL SUMMARY =====")
print(df.describe())

# Verify timestamps and sampling interval
df["timestamp"] = pd.to_datetime(
    df["original index"], unit="s", utc=True
)

df["timestamp"] = df["timestamp"].dt.tz_convert(
    "Australia/Canberra"
)

print("\n===== TIME INFORMATION =====")
print("First timestamp:", df["timestamp"].iloc[0])
print("Last timestamp:", df["timestamp"].iloc[-1])

print("\n===== SAMPLING INTERVAL =====")
print(df["timestamp"].diff().value_counts().head())

# Examine power values and battery operation
print("\n===== POWER DATA RANGES =====")

power_columns = [
    "load power (kW)",
    "solar power (kW)",
    "battery power (kW)"
]

print(df[power_columns].describe())

print("\n===== BATTERY POWER SIGN COUNTS =====")
battery_power = df["battery power (kW)"]

print("Positive values:", (battery_power > 0).sum())
print("Negative values:", (battery_power < 0).sum())
print("Zero values:", (battery_power == 0).sum())

# Classify battery operating modes
def classify_battery(power):
    if power > 0:
        return "Discharging"
    elif power < 0:
        return "Charging"
    else:
        return "Idle"

df["battery_mode"] = df["battery power (kW)"].apply(
    classify_battery
)

print("\n===== BATTERY OPERATING MODES =====")
print(df["battery_mode"].value_counts())

print("\n===== LOAD BY BATTERY MODE =====")
print(
    df.groupby("battery_mode")["load power (kW)"]
    .agg(["count", "mean", "max"])
)

# Examine battery state of charge
print("\n===== BATTERY STATE OF CHARGE =====")

print(df["battery SoC (kWh)"].describe())

print("\n===== BATTERY CAPACITY =====")
print(df["battery capacity (kWh)"].value_counts())

print("\n===== SOLAR CAPACITY =====")
print(df["solar capacity (kW)"].value_counts())

# Calculate battery state of charge percentage
df["SoC (%)"] = (
    df["battery SoC (kWh)"] /
    df["battery capacity (kWh)"]
) * 100

# Identify peak-load observations
peak_threshold = df["load power (kW)"].quantile(0.75)

df["load_category"] = df["load power (kW)"].apply(
    lambda load: "Peak Load" if load >= peak_threshold
    else "Normal Load"
)

print("\n===== PEAK LOAD ANALYSIS =====")
print("Peak-load threshold:", peak_threshold, "kW")
print(df["load_category"].value_counts())

print("\n===== COMPARISON BY LOAD CATEGORY =====")
print(
    df.groupby("load_category").agg(
        average_load=("load power (kW)", "mean"),
        average_battery_power=("battery power (kW)", "mean"),
        average_soc=("SoC (%)", "mean"),
        observations=("load power (kW)", "count")
    )
)
