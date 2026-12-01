"""Resolve scheduled sessions, not observed participation."""
from datetime import timedelta
from bih.pricing import guard

def regular_session(schedule, day):
    start = schedule["effective_from"]
    end = schedule["effective_until"]
    if day < start or (end is not None and day > end):
        return False
    first = start + timedelta(days=(schedule["weekday"]-start.weekday())%7)
    return day >= first and (day-first).days % (7*schedule["recurrence_weeks"]) == 0

def resolve_sessions(schedules, exceptions, day):
    result = []
    for schedule in schedules:
        sid = schedule["id"]
        changes = [e for e in exceptions if e["schedule_id"] == sid]
        direct = next((e for e in changes if e["session_date"] == day),None)
        origins = []
        if regular_session(schedule,day) and not direct:
            origins.append((day,"regular"))
        if direct and direct["action"] == "extra":
            origins.append((day,"extra"))
        for e in changes:
            if e["action"] == "rescheduled" and e["replacement_date"] == day:
                origins.append((e["session_date"],"rescheduled"))
        for origin,kind in origins:
            values = [schedule[k] for k in ("team_count","bowlers_per_team","games_per_session")]
            expected = values[0]*values[1]*values[2] if all(v is not None for v in values) else None
            result.append(dict(schedule,session_date=day,original_date=origin,
                               session_kind=kind,expected_games=expected))
    return sorted(result,key=lambda r:(r["start_local"],r["id"],r["original_date"]))

def list_schedules(conn, center_id):
    guard(conn)
    from psycopg.rows import dict_row
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute("SELECT * FROM center_league_schedules WHERE center_id=%s ORDER BY weekday,start_local,id",(center_id,))
        return cur.fetchall()

def list_exceptions(conn, center_id):
    guard(conn)
    from psycopg.rows import dict_row
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute("""SELECT e.* FROM league_schedule_exceptions e
            JOIN center_league_schedules s ON s.id=e.schedule_id
            WHERE s.center_id=%s ORDER BY e.session_date,e.schedule_id""",(center_id,))
        return cur.fetchall()

def add_schedule(conn, center_id, name, weekday, start, end, effective_from,
                 effective_until, recurrence, teams, bowlers, games, source, verified_on):
    errors = []
    if not name.strip():
        errors.append("League name is required.")
    if not source.strip():
        errors.append("Schedule information source is required.")
    if effective_until is not None and effective_until < effective_from:
        errors.append("Season effective until must be on or after effective from.")
    if end is not None and end == start:
        errors.append("Expected finish cannot equal scheduled start.")
    if errors:
        raise ValueError(" ".join(errors))
    guard(conn)
    return conn.execute("""INSERT INTO center_league_schedules
        (center_id,league_name,weekday,start_local,end_local,effective_from,effective_until,
         recurrence_weeks,team_count,bowlers_per_team,games_per_session,source_note,verified_on)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
        (center_id,name,weekday,start,end,effective_from,effective_until,recurrence,teams,bowlers,games,source,verified_on)).fetchone()[0]

def save_exception(conn, center_id, schedule_id, day, action, replacement, reason):
    schedules = list_schedules(conn,center_id)
    schedule = next((s for s in schedules if s["id"] == schedule_id),None)
    if schedule is None:
        raise ValueError("Schedule not found for center")
    if action not in ("cancelled","rescheduled","extra"):
        raise ValueError("Invalid action")
    regular = regular_session(schedule,day)
    if (action == "extra" and regular) or (action != "extra" and not regular):
        raise ValueError("Exception must match recurring schedule semantics")
    if action == "rescheduled" and (replacement is None or replacement == day or regular_session(schedule,replacement)):
        raise ValueError("Replacement must be a different nonregular date")
    if action != "rescheduled" and replacement is not None:
        raise ValueError("Unexpected replacement date")
    conn.execute("SELECT id FROM center_league_schedules WHERE id=%s FOR UPDATE",(schedule_id,))
    for e in list_exceptions(conn,center_id):
        if e["schedule_id"] != schedule_id or e["session_date"] == day:
            continue
        if replacement is not None and (e["session_date"] == replacement or e["replacement_date"] == replacement):
            raise ValueError("Replacement conflicts with existing exception")
        if e["replacement_date"] == day:
            raise ValueError("Date already has a rescheduled session")
    conn.execute("""INSERT INTO league_schedule_exceptions
        (schedule_id,session_date,action,replacement_date,reason) VALUES (%s,%s,%s,%s,%s)
        ON CONFLICT(schedule_id,session_date) DO UPDATE SET action=EXCLUDED.action,
        replacement_date=EXCLUDED.replacement_date,reason=EXCLUDED.reason""",
        (schedule_id,day,action,replacement,reason))

def remove_exception(conn, center_id, schedule_id, day):
    """Remove only a center-owned exception; recurring schedule remains unchanged."""
    guard(conn)
    row = conn.execute("SELECT id FROM center_league_schedules WHERE id=%s AND center_id=%s FOR UPDATE",(schedule_id,center_id)).fetchone()
    if row is None:
        raise ValueError("Schedule not found for center")
    return conn.execute("DELETE FROM league_schedule_exceptions WHERE schedule_id=%s AND session_date=%s",(schedule_id,day)).rowcount == 1
