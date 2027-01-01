CREATE TABLE laps (
    session_key INTEGER,
    driver_number INTEGER,
    lap_number INTEGER,
    date_start TIMESTAMPTZ,
    lap_duration NUMERIC(8, 3),
    PRIMARY KEY (session_key, driver_number, lap_number)
);