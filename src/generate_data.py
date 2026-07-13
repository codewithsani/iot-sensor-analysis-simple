"""Generate a reproducible raw IoT sensor dataset for portfolio analysis."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "raw" / "sensor_readings_raw.csv"
RNG = np.random.default_rng(42)

SENSORS = (
    ("sensor-001", "Berlin", 21.0, 48.0),
    ("sensor-002", "Munich", 22.5, 52.0),
    ("sensor-003", "Hamburg", 19.5, 58.0),
    ("sensor-004", "Cologne", 23.0, 46.0),
)


def build_dataset() -> pd.DataFrame:
    timestamps = pd.date_range("2026-06-01", periods=30 * 24 * 4, freq="15min", tz="UTC")
    frames: list[pd.DataFrame] = []

    for index, (sensor_id, location, base_temp, base_humidity) in enumerate(SENSORS):
        count = len(timestamps)
        hour = timestamps.hour.to_numpy() + timestamps.minute.to_numpy() / 60
        day = np.arange(count) / 96
        daily_cycle = np.sin((hour - 7) * np.pi / 12)

        frame = pd.DataFrame(
            {
                "timestamp": timestamps,
                "sensor_id": sensor_id,
                "location": location,
                "temperature": base_temp + 3.8 * daily_cycle + 0.8 * np.sin(day / 4) + RNG.normal(0, 0.45, count),
                "humidity": base_humidity - 6.5 * daily_cycle + RNG.normal(0, 1.5, count),
                "pressure": 1013 + 6 * np.sin(day / 3 + index) + RNG.normal(0, 1.1, count),
                "vibration": np.maximum(0, RNG.normal(2.0 + index * 0.12, 0.55, count)),
                "battery_level": np.maximum(8, 100 - np.arange(count) * (0.020 + index * 0.002)),
            }
        )

        anomaly_indices = RNG.choice(count, size=28, replace=False)
        frame.loc[anomaly_indices[:14], "temperature"] += RNG.choice([-15, 17], size=14)
        frame.loc[anomaly_indices[14:], "vibration"] += RNG.uniform(7, 12, size=14)
        frames.append(frame)

    data = pd.concat(frames, ignore_index=True)

    # Inject realistic data-quality issues for the cleaning step.
    for column in ("temperature", "humidity", "pressure"):
        missing = RNG.choice(len(data), size=30, replace=False)
        data.loc[missing, column] = np.nan

    duplicates = data.sample(n=24, random_state=42)
    data = pd.concat([data, duplicates], ignore_index=True).sample(frac=1, random_state=42)

    numeric = ["temperature", "humidity", "pressure", "vibration", "battery_level"]
    data[numeric] = data[numeric].round(2)
    return data.reset_index(drop=True)


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    data = build_dataset()
    data.to_csv(OUTPUT, index=False)
    print(f"Generated {len(data):,} raw rows at {OUTPUT}")


if __name__ == "__main__":
    main()

