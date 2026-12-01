CREATE TABLE center_reporting_settings (
    center_id bigint PRIMARY KEY REFERENCES centers(id),
    cutoff_hour integer NOT NULL CHECK (cutoff_hour BETWEEN 0 AND 23)
);
