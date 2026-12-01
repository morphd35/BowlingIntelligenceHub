CREATE TABLE bowling_games (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    center_id bigint NOT NULL REFERENCES centers(id),
    source_id bigint NOT NULL REFERENCES data_sources(id),
    provider_game_id text NOT NULL CHECK (length(provider_game_id) > 0),
    first_observed_at timestamptz NOT NULL DEFAULT now(),
    last_observed_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (center_id, source_id, provider_game_id),
    CHECK (last_observed_at >= first_observed_at)
);
CREATE TABLE game_observations (
    game_id bigint NOT NULL REFERENCES bowling_games(id),
    source_record_id bigint NOT NULL REFERENCES source_records(id),
    block_modified_at timestamptz,
    game_completed_at timestamptz,
    activity_type text NOT NULL DEFAULT 'unknown' CHECK (activity_type IN ('unknown','league','recreational')),
    PRIMARY KEY (game_id, source_record_id)
);
