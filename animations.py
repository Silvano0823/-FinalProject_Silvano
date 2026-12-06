
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "0-id_114.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "static", "animations")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading dataset...")

df = pd.read_csv(DATA_PATH)

df["timestamp"] = pd.to_datetime(
    df["original index"],
    unit="s",
    utc=True
).dt.tz_convert("Australia/Canberra")

# Use fewer frames for faster GIF generation
sample = df.iloc[::600].copy().reset_index(drop=True)

sample["battery_mode"] = sample["battery power (kW)"].apply(
    lambda value: (
        "Charging" if value > 0
        else "Discharging" if value < 0
        else "Idle"
    )
)

print("Preparing animation...")

fig, ax = plt.subplots(figsize=(8, 4), dpi=70)

ax.set_title("Household Battery Charging and Discharging")
ax.set_xlabel("Time")
ax.set_ylabel("Battery Power (kW)")
ax.axhline(0, color="black", linewidth=1)
ax.grid(True, alpha=0.3)

ax.set_xlim(0, len(sample) - 1)

y_min = sample["battery power (kW)"].min()
y_max = sample["battery power (kW)"].max()
ax.set_ylim(y_min - 0.2, y_max + 0.2)

line, = ax.plot([], [], linewidth=2)
status = ax.text(
    0.02, 0.95, "",
    transform=ax.transAxes,
    verticalalignment="top"
)

def update(frame):
    x = range(frame + 1)
    y = sample["battery power (kW)"].iloc[:frame + 1]

    line.set_data(x, y)

    status.set_text(
        f"Mode: {sample.loc[frame, 'battery_mode']}\n"
        f"Time: {sample.loc[frame, 'timestamp']}"
    )

    return line, status

animation = FuncAnimation(
    fig,
    update,
    frames=len(sample),
    interval=150,
    blit=False
)

output_path = os.path.join(
    OUTPUT_DIR,
    "battery_operation.gif"
)

print("Saving GIF...")

animation.save(
    output_path,
    writer=PillowWriter(fps=15),
    dpi=120
)

plt.close(fig)

print("Animation created successfully!")
print("Saved to:", output_path)
print("Frames:", len(sample))
