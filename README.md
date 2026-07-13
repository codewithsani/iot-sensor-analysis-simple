# IoT Sensor Data Analysis — Simple Version

A Docker-free data analyst portfolio project using CSV, Python/Pandas, Excel, and Power BI. PostgreSQL support is included as an optional extension.

## What the project does

1. Generates 30 days of readings from four simulated sensors.
2. Injects missing values, duplicate records, and realistic anomalies.
3. Cleans and validates the data with Pandas.
4. Detects threshold anomalies in temperature, humidity, pressure, vibration, and battery level.
5. Produces analysis-ready CSV tables for Power BI.
6. Includes a ready-made Excel dashboard and Power BI build guide.

## Requirements

- Python 3.10 or newer
- Power BI Desktop is optional but recommended
- No Docker or WSL is required

When installing Python on Windows, select **Add Python to PATH**.

## Run everything

Open PowerShell in this project folder:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\run_project.ps1
```

Or run the commands manually:

```powershell
python -m pip install -r requirements.txt
python src/generate_data.py
python src/analyze.py
```

The generated files appear in:

- `data/raw`: intentionally imperfect source data
- `data/processed`: cleaned data and Power BI-ready summaries
- `outputs/iot_analysis_dashboard.xlsx`: ready-made analytical workbook

Follow `powerbi/POWER_BI_GUIDE.md` to create the Power BI report.

## 5. Open the Excel dashboard

After running the project, open:

```text
outputs\iot_analysis_dashboard.xlsx
```

The workbook contains:

- Dashboard
- KPI summary
- Sensor summary
- Daily trends
- Anomaly records
- Data dictionary

A pre-generated copy is already included, so you can open the workbook even before rerunning Python.

## 6. Open the project in Power BI

In Power BI Desktop:

1. Select **Get data**.
2. Select **Text/CSV**.
3. Open:

   ```text
   data\processed\sensor_readings_clean.csv
   ```

4. Select **Transform Data**.
5. Confirm the column types.
6. Select **Close & Apply**.

The complete dashboard layout and DAX measures are located in:

```text
powerbi\POWER_BI_GUIDE.md
```

PostgreSQL is optional and is not required to run the CSV, Python, Excel, or Power BI portions.

## Analysis rules

A reading is flagged when:

| Measurement | Anomaly condition |
| --- | --- |
| Temperature | Below 5 °C or above 35 °C |
| Humidity | Below 20% or above 80% |
| Pressure | Below 970 hPa or above 1050 hPa |
| Vibration | Above 8 m/s² |
| Battery | Below 20% |

## Optional PostgreSQL layer

If PostgreSQL is installed locally:

1. Create a database named `iot_analytics`.
2. Install the loader dependency:

   ```powershell
   python -m pip install -r requirements-postgres.txt
   ```

3. Set your connection string and load the data:

   ```powershell
   $env:DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/iot_analytics"
   python src/load_postgres.py
   ```

Use `sql/analysis_queries.sql` for portfolio SQL analysis.

## Portfolio talking points

- Created a reproducible data pipeline for 11,520 sensor observations.
- Cleaned duplicates and missing measurements using grouped time-series interpolation.
- Designed transparent business rules for anomaly detection.
- Built KPI, sensor, daily, and hourly analytical tables.
- Prepared a Power BI dashboard specification with reusable DAX measures.
- Added an optional normalized PostgreSQL reporting layer.
