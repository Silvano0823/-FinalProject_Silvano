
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

# Reduce the dataset for faster animation
sample = df.iloc[::600].copy().reset_index(drop=True)

fig, ax = plt.subplots(figsize=(8, 4), dpi=70)

ax.set_title("Household Load and Solar Power Over Time")
ax.set_xlabel("Time")
ax.set_ylabel("Power (kW)")
ax.grid(True, alpha=0.3)

ax.set_xlim(0, len(sample) - 1)

y_min = min(
    sample["load power (kW)"].min(),
    sample["solar power (kW)"].min()
)
y_max = max(
    sample["load power (kW)"].max(),
    sample["solar power (kW)"].max()
)

ax.set_ylim(y_min - 0.5, y_max + 0.5)

load_line, = ax.plot([], [], label="Household Load")
solar_line, = ax.plot([], [], label="Solar Power")

ax.legend()

def update(frame):
    x = range(frame + 1)

    load_line.set_data(
        x,
        sample["load power (kW)"].iloc[:frame + 1]
    )

    solar_line.set_data(
        x,
        sample["solar power (kW)"].iloc[:frame + 1]
    )

    return load_line, solar_line

animation = FuncAnimation(
    fig,
    update,
    frames=len(sample),
    interval=150,
    blit=False
)

output_path = os.path.join(
    OUTPUT_DIR,
    "load_solar_animation.gif"
)

print("Saving second animation...")

animation.save(
    output_path,
    writer=PillowWriter(fps=7),
    dpi=70
)

plt.close(fig)

print("Second animation created successfully!")
print("Saved to:", output_path)
print("Frames:", len(sample))
