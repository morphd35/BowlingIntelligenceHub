CREATE TABLE centers (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL,
    timezone text NOT NULL,
    lane_count integer CHECK (lane_count > 0)
);
CREATE TABLE data_sources (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE
);
CREATE TABLE collection_runs (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    center_id bigint NOT NULL REFERENCES centers(id),
    source_id bigint NOT NULL REFERENCES data_sources(id),
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    status text NOT NULL DEFAULT 'running' CHECK (status IN ('running','success','partial','failed')),
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK ((status = 'running') = (finished_at IS NULL))
);
CREATE TABLE source_records (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES collection_runs(id),
    ordinal integer NOT NULL CHECK (ordinal >= 0),
    displayed_at timestamptz,
    line_count integer NOT NULL CHECK (line_count > 0),
    verified_source_key text,
    UNIQUE (run_id, ordinal)
);
CREATE TABLE collection_coverage (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES collection_runs(id),
    window_start timestamptz NOT NULL,
    window_end timestamptz NOT NULL,
    status text NOT NULL CHECK (status IN ('unknown','partial','verified')),
    evidence text NOT NULL,
    CHECK (window_end > window_start)
);
