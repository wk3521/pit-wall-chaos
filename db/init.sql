CREATE TABLE laps (
    session_key INTEGER,
    driver_number INTEGER,
    lap_number INTEGER,
    data_start TIMESTAMPTZ,
    lap_duration NUMERIC(8, 3)
);