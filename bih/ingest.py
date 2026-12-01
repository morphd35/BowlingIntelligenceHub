"""Transactional offline ingestion of validated provider observations."""
from bih.lanetalk_adapter import parse_page

def ingest_lanetalk(conn, center_id, source_id, payload):
    blocks = parse_page(payload)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user")
            if cur.fetchone() != ("bowlingintelligencehub", "bih_app"):
                raise ValueError("Unexpected database or role")
            cur.execute("INSERT INTO collection_runs(center_id,source_id) VALUES (%s,%s) RETURNING id", (center_id,source_id))
            run_id = cur.fetchone()[0]
            new_games = 0
            seen = set()
            for ordinal, block in enumerate(blocks):
                cur.execute("INSERT INTO source_records(run_id,ordinal,line_count,verified_source_key) VALUES (%s,%s,%s,%s) RETURNING id", (run_id,ordinal,len(block.games),block.provider_block_id))
                record_id = cur.fetchone()[0]
                for game in block.games:
                    key = game.provider_game_id
                    cur.execute("INSERT INTO bowling_games(center_id,source_id,provider_game_id) VALUES (%s,%s,%s) ON CONFLICT (center_id,source_id,provider_game_id) DO NOTHING RETURNING id", (center_id,source_id,key))
                    row = cur.fetchone()
                    if row is None:
                        cur.execute("UPDATE bowling_games SET last_observed_at=GREATEST(last_observed_at,now()) WHERE center_id=%s AND source_id=%s AND provider_game_id=%s RETURNING id", (center_id,source_id,key))
                        row = cur.fetchone()
                    else:
                        new_games += 1
                    cur.execute("INSERT INTO game_observations(game_id,source_record_id,block_modified_at,game_completed_at) VALUES (%s,%s,%s,%s)", (row[0],record_id,block.modified_at,game.completed_at))
                    seen.add(key)
            cur.execute("UPDATE collection_runs SET status='success',finished_at=clock_timestamp() WHERE id=%s", (run_id,))
    return {"run_id":run_id,"records":len(blocks),"unique_observed":len(seen),"new_games":new_games,"coverage":"unknown"}
