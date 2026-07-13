"""Clean IoT readings and produce analysis tables for Power BI."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "sensor_readings_raw.csv"
PROCESSED = ROOT / "data" / "processed"

NUMERIC_COLUMNS = ["temperature", "humidity", "pressure", "vibration", "battery_level"]


def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    cleaned = data.drop_duplicates(subset=["timestamp", "sensor_id"]).copy()
    cleaned["timestamp"] = pd.to_datetime(cleaned["timestamp"], utc=True, errors="coerce")
    cleaned = cleaned.dropna(subset=["timestamp", "sensor_id", "location"])

    cleaned = cleaned.sort_values(["sensor_id", "timestamp"])
    cleaned[NUMERIC_COLUMNS] = cleaned.groupby("sensor_id")[NUMERIC_COLUMNS].transform(
        lambda values: values.interpolate(limit_direction="both")
    )

    conditions = pd.DataFrame(
        {
            "temperature": ~cleaned["temperature"].between(5, 35),
            "humidity": ~cleaned["humidity"].between(20, 80),
            "pressure": ~cleaned["pressure"].between(970, 1050),
            "vibration": cleaned["vibration"] > 8,
            "battery": cleaned["battery_level"] < 20,
        },
        index=cleaned.index,
    )
    cleaned["is_anomaly"] = conditions.any(axis=1)
    cleaned["anomaly_reason"] = conditions.apply(
        lambda row: ", ".join(row.index[row].tolist()) if row.any() else "none", axis=1
    )
    cleaned["status"] = cleaned["is_anomaly"].map({True: "Anomaly", False: "Normal"})
    cleaned["date"] = cleaned["timestamp"].dt.date
    cleaned["hour"] = cleaned["timestamp"].dt.hour
    cleaned["month"] = cleaned["timestamp"].dt.strftime("%Y-%m")
    return cleaned.reset_index(drop=True)


def create_outputs(data: pd.DataFrame) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    data.to_csv(PROCESSED / "sensor_readings_clean.csv", index=False)
    data.loc[data["is_anomaly"]].to_csv(PROCESSED / "anomaly_events.csv", index=False)

    sensor_summary = (
        data.groupby(["sensor_id", "location"], as_index=False)
        .agg(
            reading_count=("timestamp", "count"),
            avg_temperature=("temperature", "mean"),
            avg_humidity=("humidity", "mean"),
            avg_pressure=("pressure", "mean"),
            avg_vibration=("vibration", "mean"),
            min_battery=("battery_level", "min"),
            anomaly_count=("is_anomaly", "sum"),
        )
    )
    sensor_summary["anomaly_rate"] = sensor_summary["anomaly_count"] / sensor_summary["reading_count"]
    sensor_summary.round(3).to_csv(PROCESSED / "sensor_summary.csv", index=False)

    daily_summary = (
        data.groupby(["date", "location"], as_index=False)
        .agg(
            avg_temperature=("temperature", "mean"),
            avg_humidity=("humidity", "mean"),
            avg_pressure=("pressure", "mean"),
            avg_vibration=("vibration", "mean"),
            anomaly_count=("is_anomaly", "sum"),
            reading_count=("timestamp", "count"),
        )
    )
    daily_summary.round(3).to_csv(PROCESSED / "daily_summary.csv", index=False)

    hourly_summary = (
        data.groupby(["hour", "location"], as_index=False)
        .agg(
            avg_temperature=("temperature", "mean"),
            avg_humidity=("humidity", "mean"),
            avg_vibration=("vibration", "mean"),
            anomaly_count=("is_anomaly", "sum"),
        )
    )
    hourly_summary.round(3).to_csv(PROCESSED / "hourly_summary.csv", index=False)

    kpis = pd.DataFrame(
        {
            "metric": [
                "Total readings",
                "Active sensors",
                "Anomaly count",
                "Anomaly rate",
                "Average temperature",
                "Average humidity",
                "Lowest battery level",
            ],
            "value": [
                len(data),
                data["sensor_id"].nunique(),
                int(data["is_anomaly"].sum()),
                data["is_anomaly"].mean(),
                data["temperature"].mean(),
                data["humidity"].mean(),
                data["battery_level"].min(),
            ],
        }
    )
    kpis.to_csv(PROCESSED / "kpi_summary.csv", index=False)


def main() -> None:
    if not RAW_FILE.exists():
        raise FileNotFoundError("Raw dataset not found. Run src/generate_data.py first.")
    raw = pd.read_csv(RAW_FILE)
    cleaned = clean_data(raw)
    create_outputs(cleaned)
    print(f"Cleaned {len(cleaned):,} rows and wrote Power BI tables to {PROCESSED}")


if __name__ == "__main__":
    main()

