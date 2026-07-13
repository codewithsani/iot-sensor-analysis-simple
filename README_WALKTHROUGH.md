# IoT Sensor Data Analysis — Complete Project Walkthrough

This document explains what the project does, how information moves through it, and what each major code section is responsible for.

## 1. Project purpose

The project simulates an IoT monitoring system with four sensors in Berlin, Munich, Hamburg, and Cologne. Each sensor records:

- Temperature
- Humidity
- Atmospheric pressure
- Vibration
- Battery level
- Timestamp and location

The project generates imperfect source data, cleans it, detects abnormal measurements, creates analytical tables, and prepares the results for Excel, Power BI, SQL, and optionally PostgreSQL.

```text
Generate raw data
       ↓
Clean and validate
       ↓
Detect anomalies
       ↓
Create analytical CSV files
       ↓
Excel / Power BI / PostgreSQL
```

## 2. Running the pipeline

The main entry point is `run_project.ps1`.

```powershell
$ErrorActionPreference = "Stop"
```

This tells PowerShell to stop immediately if any command fails.

```powershell
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found..."
}
```

This checks that Python is installed and available through the `python` command.

```powershell
python -m pip install -r requirements.txt
```

This installs Pandas and NumPy. Pandas handles tables, cleaning, grouping, and CSV files. NumPy performs numerical calculations and generates simulated values.

The script then executes:

```powershell
python src/generate_data.py
python src/analyze.py
```

The first program creates the raw dataset. The second cleans and analyses it.

## 3. Generating the raw sensor data

The generator is `src/generate_data.py`.

### Imports and file locations

```python
from pathlib import Path
import numpy as np
import pandas as pd
```

- `Path` creates reliable paths to project files.
- NumPy generates patterns, noise, and random values.
- Pandas creates the table and exports it to CSV.

```python
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "raw" / "sensor_readings_raw.csv"
```

`ROOT` identifies the project folder. `OUTPUT` defines the raw CSV destination.

### Reproducible randomness

```python
RNG = np.random.default_rng(42)
```

The number `42` is a random seed. It makes every run generate the same dataset, allowing other analysts to reproduce the results.

### Sensor configuration

```python
SENSORS = (
    ("sensor-001", "Berlin", 21.0, 48.0),
    ("sensor-002", "Munich", 22.5, 52.0),
    ("sensor-003", "Hamburg", 19.5, 58.0),
    ("sensor-004", "Cologne", 23.0, 46.0),
)
```

Each tuple contains a sensor ID, location, base temperature, and base humidity.

### Creating timestamps

```python
timestamps = pd.date_range(
    "2026-06-01",
    periods=30 * 24 * 4,
    freq="15min",
    tz="UTC",
)
```

The generator creates one reading every 15 minutes for 30 days:

```text
30 days × 24 hours × 4 readings per hour = 2,880 readings per sensor
2,880 readings × 4 sensors = 11,520 original readings
```

### Simulating temperature

```python
base_temp + 3.8 * daily_cycle + 0.8 * np.sin(day / 4) + random_noise
```

Temperature contains a city-specific base value, a daily heating and cooling cycle, a slower multi-day trend, and small random measurement noise.

### Simulating humidity

```python
base_humidity - 6.5 * daily_cycle + random_noise
```

Humidity normally decreases as the simulated temperature increases, so the daily cycle is subtracted.

### Simulating pressure

```python
1013 + gradual_pattern + random_noise
```

Pressure is centred around 1013 hPa with gradual variation and measurement noise.

### Simulating vibration

```python
np.maximum(0, RNG.normal(...))
```

`np.maximum` prevents vibration from becoming negative.

### Simulating battery level

```python
100 - np.arange(count) * discharge_rate
```

The battery starts near 100% and gradually decreases during the 30-day period.

### Injecting unusual readings

```python
anomaly_indices = RNG.choice(count, size=28, replace=False)
```

Twenty-eight random timestamps are selected for each sensor. Half receive a large temperature change and half receive unusually high vibration.

```python
frame.loc[anomaly_indices[:14], "temperature"] += ...
frame.loc[anomaly_indices[14:], "vibration"] += ...
```

These abnormal values give the anomaly detector meaningful events to find.

### Injecting missing values

```python
for column in ("temperature", "humidity", "pressure"):
    missing = RNG.choice(len(data), size=30, replace=False)
    data.loc[missing, column] = np.nan
```

Thirty missing values are added to each of three columns, creating 90 missing measurements for the cleaning stage.

### Injecting duplicates

```python
duplicates = data.sample(n=24, random_state=42)
data = pd.concat([data, duplicates])
```

This adds 24 duplicate records:

```text
11,520 original readings + 24 duplicates = 11,544 raw rows
```

### Saving the raw file

```python
data.to_csv(OUTPUT, index=False)
```

The result is written to `data/raw/sensor_readings_raw.csv`.

## 4. Cleaning and validating the data

The cleaning pipeline is `src/analyze.py`.

### Removing duplicates

```python
cleaned = data.drop_duplicates(subset=["timestamp", "sensor_id"]).copy()
```

A row is duplicated when the same sensor has more than one record for the same timestamp. Removing 24 duplicates reduces 11,544 raw rows to 11,520 clean rows.

### Converting timestamps

```python
cleaned["timestamp"] = pd.to_datetime(
    cleaned["timestamp"], utc=True, errors="coerce"
)
```

This converts timestamp text to real UTC datetime values. Invalid timestamp text becomes a missing value instead of crashing the program.

### Removing unusable records

```python
cleaned = cleaned.dropna(subset=["timestamp", "sensor_id", "location"])
```

Records without a timestamp, sensor ID, or location cannot be analysed reliably, so they are removed.

### Filling missing measurements

```python
cleaned = cleaned.sort_values(["sensor_id", "timestamp"])
cleaned[NUMERIC_COLUMNS] = cleaned.groupby("sensor_id")[NUMERIC_COLUMNS].transform(
    lambda values: values.interpolate(limit_direction="both")
)
```

The data is sorted by sensor and timestamp before interpolation. Interpolation estimates a missing value using nearby measurements. Grouping by sensor prevents values from one city from being used to fill another sensor's missing measurement.

Example:

```text
10:00 temperature = 20°C
10:15 temperature = missing
10:30 temperature = 22°C
Estimated 10:15 temperature ≈ 21°C
```

## 5. Detecting anomalies

The project uses transparent threshold rules:

```python
"temperature": ~cleaned["temperature"].between(5, 35)
"humidity": ~cleaned["humidity"].between(20, 80)
"pressure": ~cleaned["pressure"].between(970, 1050)
"vibration": cleaned["vibration"] > 8
"battery": cleaned["battery_level"] < 20
```

A measurement is abnormal when:

| Measurement | Anomaly condition |
| --- | --- |
| Temperature | Below 5°C or above 35°C |
| Humidity | Below 20% or above 80% |
| Pressure | Below 970 hPa or above 1050 hPa |
| Vibration | Above 8 m/s² |
| Battery | Below 20% |

```python
cleaned["is_anomaly"] = conditions.any(axis=1)
```

If any rule is violated, the complete reading is marked as anomalous.

```python
cleaned["anomaly_reason"] = conditions.apply(...)
```

This creates explanations such as `temperature`, `vibration`, `temperature, vibration`, or `none`.

```python
cleaned["status"] = cleaned["is_anomaly"].map(
    {True: "Anomaly", False: "Normal"}
)
```

This creates a user-friendly category for Excel and Power BI.

### Time-analysis columns

```python
cleaned["date"] = cleaned["timestamp"].dt.date
cleaned["hour"] = cleaned["timestamp"].dt.hour
cleaned["month"] = cleaned["timestamp"].dt.strftime("%Y-%m")
```

These columns support daily, hourly, and monthly analysis.

## 6. Analytical output files

The `create_outputs()` function creates several Power BI-ready tables.

### `sensor_readings_clean.csv`

The primary dataset containing all 11,520 cleaned readings. This is the main file to import into Power BI.

### `anomaly_events.csv`

Contains only rows where `is_anomaly` is true. The generated project contains 92 detected anomaly events.

### `sensor_summary.csv`

Groups the data by sensor and location and calculates:

- Reading count
- Average temperature
- Average humidity
- Average pressure
- Average vibration
- Minimum battery level
- Anomaly count
- Anomaly rate

The anomaly rate is calculated as:

```python
anomaly_count / reading_count
```

### `daily_summary.csv`

Groups the data by date and location. It supports daily temperature, humidity, pressure, vibration, and anomaly charts.

### `hourly_summary.csv`

Groups the data by hour and location. It helps reveal how measurements change during a typical day.

### `kpi_summary.csv`

Contains the dashboard KPIs:

- Total readings: 11,520
- Active sensors: 4
- Anomaly count: 92
- Anomaly rate: approximately 0.80%
- Average temperature
- Average humidity
- Lowest battery level

## 7. Excel dashboard

The included workbook is `outputs/iot_analysis_dashboard.xlsx`.

| Sheet | Purpose |
| --- | --- |
| Dashboard | Main KPIs and charts |
| KPI Summary | Overall project metrics |
| Sensor Summary | Comparison between sensors |
| Daily Trends | Daily results by location |
| Anomalies | Individual abnormal readings |
| Chart Data | Supporting data for workbook charts |
| Data Dictionary | Explanation of every field |

The workbook is a prepared snapshot based on the reproducible dataset. The Python pipeline updates the CSV files but does not rebuild the Excel workbook. Because the generator uses the fixed random seed `42`, rerunning the project produces the same source data, so the included workbook remains consistent.

## 8. Power BI

Import `data/processed/sensor_readings_clean.csv` into Power BI Desktop. The complete instructions are in `powerbi/POWER_BI_GUIDE.md`.

Important DAX measures include:

```DAX
Total Readings = COUNTROWS(sensor_readings_clean)
```

This counts all clean readings.

```DAX
Active Sensors = DISTINCTCOUNT(sensor_readings_clean[sensor_id])
```

This counts unique sensors.

```DAX
Anomaly Count =
CALCULATE(
    COUNTROWS(sensor_readings_clean),
    sensor_readings_clean[is_anomaly] = TRUE()
)
```

This counts only anomalous readings.

```DAX
Anomaly Rate = DIVIDE([Anomaly Count], [Total Readings], 0)
```

This calculates the percentage of readings that are anomalous while safely handling division by zero.

Recommended Power BI visuals include KPI cards, a daily temperature line chart, an anomaly count bar chart, an hourly operating-pattern chart, a status donut chart, an anomaly table, and slicers for date, location, sensor, and status.

## 9. Optional PostgreSQL layer

PostgreSQL is not required for the CSV, Python, Excel, or Power BI portions. It is included to demonstrate database and SQL skills.

### Database structure

`sql/schema.sql` creates the `sensor_readings` table.

```sql
PRIMARY KEY (sensor_id, timestamp)
```

The primary key prevents the same sensor and timestamp combination from being inserted twice. Indexes on timestamp, location, and anomaly status improve filtering and analysis queries.

### Loading the database

`src/load_postgres.py`:

1. Reads the PostgreSQL connection string from `DATABASE_URL`.
2. Loads `sensor_readings_clean.csv`.
3. Executes `sql/schema.sql`.
4. Clears existing rows from the table.
5. Inserts the cleaned readings.
6. Commits the database transaction.

### SQL analysis

`sql/analysis_queries.sql` contains queries for:

- Daily temperature and humidity trends
- Sensors ranked by anomaly rate
- The 100 most recent anomalies
- Hourly temperature and vibration patterns

## 10. How to describe the project in an interview

This project is a small reproducible ETL pipeline:

- **Extract:** Generate or receive raw IoT sensor readings.
- **Transform:** Remove duplicates, fill missing measurements, validate values, create time fields, and detect anomalies with Pandas.
- **Load:** Export analysis-ready CSV tables and optionally load the clean dataset into PostgreSQL.
- **Visualize:** Present operational KPIs and trends in Excel and Power BI.

A concise interview explanation is:

> I built a reproducible IoT analytics pipeline for four simulated sensors. The project generates 30 days of readings, injects realistic data-quality problems, removes duplicates, fills missing time-series measurements, applies transparent anomaly rules, and produces Power BI-ready summary tables. I also created an Excel dashboard, reusable DAX measures, SQL analysis queries, and an optional PostgreSQL loading layer.

## 11. File map

```text
iot-sensor-analysis-simple/
├── run_project.ps1                 Run the Python pipeline
├── requirements.txt                Pandas and NumPy dependencies
├── requirements-postgres.txt       Optional PostgreSQL dependency
├── src/
│   ├── generate_data.py            Generate the raw sensor dataset
│   ├── analyze.py                  Clean, detect anomalies, and create summaries
│   └── load_postgres.py            Load clean data into PostgreSQL
├── data/
│   ├── raw/                        Intentionally imperfect source data
│   └── processed/                  Clean and summary CSV files
├── outputs/
│   └── iot_analysis_dashboard.xlsx Excel dashboard
├── powerbi/
│   └── POWER_BI_GUIDE.md           Power BI import, DAX, and visual instructions
└── sql/
    ├── schema.sql                  PostgreSQL table definition
    └── analysis_queries.sql        Example analytical SQL queries
```
