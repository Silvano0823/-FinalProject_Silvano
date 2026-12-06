
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import os

# Load and prepare the dataset
DATA_PATH = "data/0-id_114.csv"

df = pd.read_csv(DATA_PATH)

df["timestamp"] = pd.to_datetime(
    df["original index"],
    unit="s",
    utc=True
).dt.tz_convert("Australia/Canberra")

# Select one day with the highest household load
df["date"] = df["timestamp"].dt.date

daily_peak = df.groupby("date")["load power (kW)"].max()
selected_date = daily_peak.idxmax()

day_data = df[df["date"] == selected_date].copy()
day_data = day_data.reset_index(drop=True)

# Create output folder
os.makedirs("visualizations", exist_ok=True)

# Animation 1: Household Energy Power
fig, ax = plt.subplots(figsize=(10, 5))

ax.set_title(f"Household Energy Power - {selected_date}")
ax.set_xlabel("Time")
ax.set_ylabel("Power (kW)")
ax.grid(True)

ax.set_xlim(0, len(day_data) - 1)

power_columns = [
    "load power (kW)",
    "solar power (kW)",
    "battery power (kW)"
]

minimum = day_data[power_columns].min().min()
maximum = day_data[power_columns].max().max()

ax.set_ylim(minimum - 0.5, maximum + 0.5)

load_line, = ax.plot([], [], label="Household Load")
solar_line, = ax.plot([], [], label="Solar Power")
battery_line, = ax.plot([], [], label="Battery Power")

ax.legend()

def update_power(frame):
    x = range(frame + 1)

    load_line.set_data(
        x,
        day_data["load power (kW)"].iloc[:frame + 1]
    )

    solar_line.set_data(
        x,
        day_data["solar power (kW)"].iloc[:frame + 1]
    )

    battery_line.set_data(
        x,
        day_data["battery power (kW)"].iloc[:frame + 1]
    )

    return load_line, solar_line, battery_line

power_animation = animation.FuncAnimation(
    fig,
    update_power,
    frames=range(0, len(day_data), 3),
    interval=50,
    blit=True
)

power_animation.save(
    "visualizations/daily_energy_power.gif",
    writer=animation.PillowWriter(fps=10)
)

plt.close(fig)

print("First animation generated successfully!")

# Animation 2: Battery State of Charge
fig, ax = plt.subplots(figsize=(10, 5))

ax.set_title(f"Battery State of Charge - {selected_date}")
ax.set_xlabel("Time")
ax.set_ylabel("State of Charge (%)")
ax.set_ylim(0, 100)
ax.set_xlim(0, len(day_data) - 1)
ax.grid(True)

soc = (
    day_data["battery SoC (kWh)"] /
    day_data["battery capacity (kWh)"]
) * 100

soc_line, = ax.plot([], [], label="Battery SoC")
ax.legend()

def update_soc(frame):
    x = range(frame + 1)

    soc_line.set_data(
        x,
        soc.iloc[:frame + 1]
    )

    return soc_line,

soc_animation = animation.FuncAnimation(
    fig,
    update_soc,
    frames=range(0, len(day_data), 3),
    interval=50,
    blit=True
)

soc_animation.save(
    "visualizations/daily_battery_soc.gif",
    writer=animation.PillowWriter(fps=10)
)

plt.close(fig)

print("Second animation generated successfully!")
print("Selected date:", selected_date)
print("Both animations saved in the visualizations folder.")
