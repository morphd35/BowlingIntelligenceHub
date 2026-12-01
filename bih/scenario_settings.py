"""Private center-specific scenario preferences, not pricing evidence."""
from bih.pricing import guard

def load_settings(conn, center_id):
    guard(conn)
    row = conn.execute("SELECT league_fee,recreational_fee,games_per_session,league_share,complimentary_share FROM center_scenario_settings WHERE center_id=%s",(center_id,)).fetchone()
    if row is None:
        return (0.0,0.0,3,75,0)
    return (float(row[0]),float(row[1]),*row[2:])

def save_settings(conn, center_id, fee, rec, games, share, free):
    guard(conn)
    conn.execute("""INSERT INTO center_scenario_settings
        (center_id,league_fee,recreational_fee,games_per_session,league_share,complimentary_share)
        VALUES (%s,%s,%s,%s,%s,%s)
        ON CONFLICT (center_id) DO UPDATE SET league_fee=excluded.league_fee,
        recreational_fee=excluded.recreational_fee,games_per_session=excluded.games_per_session,
        league_share=excluded.league_share,complimentary_share=excluded.complimentary_share""",
        (center_id,fee,rec,games,share,free))
