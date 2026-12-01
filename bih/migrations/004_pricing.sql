CREATE TABLE pricing_models (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 center_id bigint NOT NULL REFERENCES centers(id),
 activity_type text NOT NULL CHECK(activity_type IN ('league','recreational')),
 scope text NOT NULL CHECK(length(trim(scope)) > 0),
 effective_from date NOT NULL,
 session_fee numeric(12,2) NOT NULL CHECK(session_fee >= 0 AND session_fee <> 'NaN'::numeric),
 games_per_session integer NOT NULL CHECK(games_per_session > 0),
 evidence_status text NOT NULL CHECK(evidence_status IN ('documented','estimated')),
 evidence_note text NOT NULL CHECK(length(trim(evidence_note)) > 0),
 UNIQUE(center_id,activity_type,scope,effective_from)
);
