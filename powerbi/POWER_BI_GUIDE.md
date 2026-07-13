# Build the Power BI dashboard

## Import the data

1. Open Power BI Desktop.
2. Select **Get data → Text/CSV**.
3. Import `data/processed/sensor_readings_clean.csv`.
4. In Power Query, confirm these types:
   - `timestamp`: Date/Time/Timezone
   - `date`: Date
   - `hour`: Whole number
   - `is_anomaly`: True/False
   - Sensor measurements: Decimal number
5. Select **Close & Apply**.

## Create these measures

```DAX
Total Readings = COUNTROWS(sensor_readings_clean)

Active Sensors = DISTINCTCOUNT(sensor_readings_clean[sensor_id])

Anomaly Count =
CALCULATE(
    COUNTROWS(sensor_readings_clean),
    sensor_readings_clean[is_anomaly] = TRUE()
)

Anomaly Rate = DIVIDE([Anomaly Count], [Total Readings], 0)

Average Temperature = AVERAGE(sensor_readings_clean[temperature])

Average Humidity = AVERAGE(sensor_readings_clean[humidity])

Minimum Battery = MIN(sensor_readings_clean[battery_level])
```

Format `Anomaly Rate` as a percentage with two decimal places.

## Dashboard layout

Top row cards:

- Total Readings
- Active Sensors
- Anomaly Count
- Anomaly Rate
- Minimum Battery

Charts:

- Line chart: `date` on the X-axis, Average Temperature as the value, and `location` as the legend.
- Clustered bar chart: `sensor_id` on the Y-axis and Anomaly Count on the X-axis.
- Line chart: `hour` on the X-axis and Average Temperature plus Average Humidity as values.
- Donut chart: `status` as the legend and Total Readings as the value.
- Table: timestamp, sensor ID, location, anomaly reason, temperature, vibration; filter it to `is_anomaly = True`.

Add slicers for date, location, sensor ID, and status.

## Suggested design

- Page title: **IoT Sensor Operations Dashboard**
- Canvas: 16:9
- Primary color: dark navy `#15324B`
- Normal readings: teal `#2A9D8F`
- Anomalies: red `#E76F51`
- Background: light gray `#F4F6F8`

