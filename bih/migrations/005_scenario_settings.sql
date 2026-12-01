CREATE TABLE center_scenario_settings (
 center_id bigint PRIMARY KEY REFERENCES centers(id),
 league_fee numeric(12,2) NOT NULL CHECK (league_fee >= 0 AND league_fee <> 'NaN'::numeric),
 recreational_fee numeric(12,2) NOT NULL CHECK (recreational_fee >= 0 AND recreational_fee <> 'NaN'::numeric),
 games_per_session integer NOT NULL CHECK (games_per_session > 0),
 league_share integer NOT NULL CHECK (league_share BETWEEN 0 AND 100),
 complimentary_share integer NOT NULL CHECK (complimentary_share BETWEEN 0 AND 100)
);
