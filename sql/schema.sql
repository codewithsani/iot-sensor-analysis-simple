CREATE TABLE IF NOT EXISTS sensor_readings (
    timestamp TIMESTAMPTZ NOT NULL,
    sensor_id VARCHAR(30) NOT NULL,
    location VARCHAR(100) NOT NULL,
    temperature NUMERIC(7, 2),
    humidity NUMERIC(7, 2),
    pressure NUMERIC(8, 2),
    vibration NUMERIC(7, 2),
    battery_level NUMERIC(7, 2),
    is_anomaly BOOLEAN NOT NULL,
    anomaly_reason VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL,
    reading_date DATE NOT NULL,
    reading_hour SMALLINT NOT NULL,
    reading_month CHAR(7) NOT NULL,
    PRIMARY KEY (sensor_id, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_sensor_readings_timestamp ON sensor_readings (timestamp);
CREATE INDEX IF NOT EXISTS idx_sensor_readings_location ON sensor_readings (location);
CREATE INDEX IF NOT EXISTS idx_sensor_readings_anomaly ON sensor_readings (is_anomaly);

