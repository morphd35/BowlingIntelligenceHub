CREATE TABLE center_operating_profiles (
    center_id bigint NOT NULL REFERENCES centers(id),
    effective_from date NOT NULL,
    weekday integer NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    opening_hour integer CHECK (opening_hour BETWEEN 0 AND 23),
    league_status text NOT NULL CHECK (league_status IN ('unknown','possible','scheduled','none')),
    PRIMARY KEY (center_id,effective_from,weekday)
);
