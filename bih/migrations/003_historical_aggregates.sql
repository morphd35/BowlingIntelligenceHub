CREATE TABLE historical_captures (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 center_id bigint NOT NULL REFERENCES centers(id),
 source_id bigint NOT NULL REFERENCES data_sources(id),
 fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
 assumed_year integer NOT NULL CHECK (assumed_year BETWEEN 1900 AND 9999),
 accepted_records integer NOT NULL CHECK (accepted_records >= 0),
 rejected_records integer NOT NULL CHECK (rejected_records >= 0),
 imported_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(center_id,source_id,fingerprint,assumed_year)
);
CREATE TABLE historical_hourly_counts (
 capture_id bigint NOT NULL REFERENCES historical_captures(id),
 block_hour_local timestamp NOT NULL,
 candidate_lines integer NOT NULL CHECK (candidate_lines > 0),
 PRIMARY KEY(capture_id,block_hour_local)
);
CREATE VIEW historical_daily_counts AS
 SELECT capture_id, block_hour_local::date AS block_date, sum(candidate_lines) AS candidate_lines
 FROM historical_hourly_counts GROUP BY capture_id,block_hour_local::date;
