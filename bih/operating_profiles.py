"""Operator-entered weekly operating context; not game classification."""
from bih.pricing import guard

def save_profile_day(conn, center_id, effective_from, weekday, opening_hour, league_status):
    if type(weekday) is not int or not 0 <= weekday <= 6:
        raise ValueError("Invalid weekday")
    if opening_hour is not None and (type(opening_hour) is not int or not 0 <= opening_hour <= 23):
        raise ValueError("Invalid opening hour")
    if league_status not in ("unknown","possible","scheduled","none"):
        raise ValueError("Invalid league status")
    guard(conn)
    conn.execute("""INSERT INTO center_operating_profiles
        (center_id,effective_from,weekday,opening_hour,league_status)
        VALUES (%s,%s,%s,%s,%s)
        ON CONFLICT(center_id,effective_from,weekday) DO UPDATE
        SET opening_hour=EXCLUDED.opening_hour,league_status=EXCLUDED.league_status""",
        (center_id,effective_from,weekday,opening_hour,league_status))

def resolve_profile(conn, center_id, as_of):
    guard(conn)
    rows=conn.execute("""SELECT DISTINCT ON (weekday) weekday,opening_hour,league_status,effective_from
        FROM center_operating_profiles WHERE center_id=%s AND effective_from<=%s
        ORDER BY weekday,effective_from DESC""",(center_id,as_of)).fetchall()
    return {day:dict(opening_hour=hour,league_status=status,effective_from=start)
            for day,hour,status,start in rows}
