"""Optional loader for users with a local PostgreSQL installation."""

import os
from pathlib import Path

import pandas as pd
import psycopg

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "processed" / "sensor_readings_clean.csv"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"


def main() -> None:
    connection_string = os.getenv(
        "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/iot_analytics"
    )
    data = pd.read_csv(DATA_FILE)

    with psycopg.connect(connection_string) as connection:
        with connection.cursor() as cursor:
            cursor.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
            cursor.execute("TRUNCATE TABLE sensor_readings")
            rows = data.where(pd.notna(data), None).itertuples(index=False, name=None)
            cursor.executemany(
                """
                INSERT INTO sensor_readings (
                    timestamp, sensor_id, location, temperature, humidity, pressure,
                    vibration, battery_level, is_anomaly, anomaly_reason, status,
                    reading_date, reading_hour, reading_month
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                rows,
            )
        connection.commit()
    print(f"Loaded {len(data):,} rows into PostgreSQL")


if __name__ == "__main__":
    main()

