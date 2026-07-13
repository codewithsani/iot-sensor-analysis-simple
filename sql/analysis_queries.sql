-- Daily temperature and humidity trend
SELECT
    reading_date,
    location,
    ROUND(AVG(temperature), 2) AS avg_temperature,
    ROUND(AVG(humidity), 2) AS avg_humidity
FROM sensor_readings
GROUP BY reading_date, location
ORDER BY reading_date, location;

-- Sensors ranked by anomaly rate
SELECT
    sensor_id,
    location,
    COUNT(*) AS reading_count,
    COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_anomaly) / COUNT(*), 2) AS anomaly_rate_pct
FROM sensor_readings
GROUP BY sensor_id, location
ORDER BY anomaly_rate_pct DESC;

-- Recent anomalies
SELECT timestamp, sensor_id, location, anomaly_reason, temperature, vibration
FROM sensor_readings
WHERE is_anomaly
ORDER BY timestamp DESC
LIMIT 100;

-- Hourly operating pattern
SELECT
    reading_hour,
    ROUND(AVG(temperature), 2) AS avg_temperature,
    ROUND(AVG(vibration), 2) AS avg_vibration
FROM sensor_readings
GROUP BY reading_hour
ORDER BY reading_hour;

