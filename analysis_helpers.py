
import os
import pandas as pd
import numpy as np

# Locate the project dataset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "0-id_114.csv")



def load_analysis_data():

    try:
        # Check if the dataset exists
        if not os.path.exists(DATA_PATH):
            raise FileNotFoundError(
                f"Dataset not found: {DATA_PATH}"
            )

        # Load dataset
        df = pd.read_csv(DATA_PATH)

        # Convert timestamps into readable dates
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

        return df, peak_threshold

    except FileNotFoundError:
        raise

    except pd.errors.EmptyDataError:
        raise ValueError("The dataset file is empty.")

    except pd.errors.ParserError:
        raise ValueError("The dataset file could not be read.")

    except KeyError as error:
        raise ValueError(
            f"Required dataset column is missing: {error}"
        )


    # Load dataset
    df = pd.read_csv(DATA_PATH)

    # Convert timestamps into readable dates
    df["timestamp"] = pd.to_datetime(
        df["original index"],
        unit="s",
        utc=True
    ).dt.tz_convert("Australia/Canberra")

    # Classify battery operating modes
    # Based on the observed relationship between battery
    # power and changes in State of Charge.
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

    return df, peak_threshold


def get_analysis_statistics(df, peak_threshold):

    # Overall statistics
    overall_stats = df[[
        "load power (kW)",
        "solar power (kW)",
        "battery power (kW)",
        "SoC (%)"
    ]].describe().round(3)

    # Battery mode comparison
    mode_comparison = df.groupby("battery_mode").agg(
        average_load=("load power (kW)", "mean"),
        average_battery_power=("battery power (kW)", "mean"),
        average_soc=("SoC (%)", "mean"),
        observations=("battery power (kW)", "count")
    ).round(3)

    # Load category comparison
    load_comparison = df.groupby("load_category").agg(
        average_load=("load power (kW)", "mean"),
        average_battery_power=("battery power (kW)", "mean"),
        average_soc=("SoC (%)", "mean"),
        observations=("battery power (kW)", "count")
    ).round(3)

    return {
        "total_observations": len(df),
        "peak_threshold": round(peak_threshold, 4),
        "battery_modes": df["battery_mode"].value_counts().to_dict(),
        "overall_stats": overall_stats.to_dict(),
        "mode_comparison": mode_comparison.to_dict(orient="index"),
        "load_comparison": load_comparison.to_dict(orient="index")
    }


def get_dataset_preview(df, rows=10):

    preview_columns = [
        "timestamp",
        "load power (kW)",
        "solar power (kW)",
        "battery power (kW)",
        "battery SoC (kWh)",
        "SoC (%)",
        "battery_mode",
        "load_category"
    ]

    return df[preview_columns].head(rows)
