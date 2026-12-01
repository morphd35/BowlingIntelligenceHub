CREATE TABLE center_league_schedules (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    center_id bigint NOT NULL REFERENCES centers(id),
    league_name text NOT NULL CHECK (length(trim(league_name)) > 0),
    weekday integer NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    start_local time NOT NULL,
    end_local time,
    effective_from date NOT NULL,
    effective_until date CHECK (effective_until >= effective_from),
    recurrence_weeks integer NOT NULL DEFAULT 1 CHECK (recurrence_weeks > 0),
    team_count integer CHECK (team_count > 0),
    bowlers_per_team integer CHECK (bowlers_per_team > 0),
    games_per_session integer CHECK (games_per_session > 0),
    source_note text NOT NULL CHECK (length(trim(source_note)) > 0),
    verified_on date,
    CHECK (end_local IS NULL OR end_local <> start_local)
);
CREATE TABLE league_schedule_exceptions (
    schedule_id bigint NOT NULL REFERENCES center_league_schedules(id),
    session_date date NOT NULL,
    action text NOT NULL CHECK (action IN ('cancelled','rescheduled','extra')),
    replacement_date date,
    reason text NOT NULL CHECK (length(trim(reason)) > 0),
    PRIMARY KEY (schedule_id,session_date),
    CHECK ((action = 'rescheduled' AND replacement_date IS NOT NULL AND replacement_date <> session_date)
        OR (action <> 'rescheduled' AND replacement_date IS NULL))
);
