"""Capture-scoped historical reports; never combine overlapping captures."""
from datetime import date, timedelta

def period_start(day, period):
    if period == "day":
        return day
    if period == "week":
        return day - timedelta(days=day.weekday())
    if period == "month":
        return day.replace(day=1)
    if period == "quarter":
        return day.replace(month=((day.month-1)//3)*3+1,day=1)
    raise ValueError("Unsupported period")

def historical_report(conn, center_id, period="day"):
    period_start(date.today(),period)
    if conn.execute("SELECT current_database(), current_user").fetchone() != ("bowlingintelligencehub","bih_app"):
        raise ValueError("Unexpected database or role")
    rows = conn.execute("""SELECT c.id,c.source_id,d.block_date,d.candidate_lines
        FROM historical_captures c JOIN historical_daily_counts d ON d.capture_id=c.id
        WHERE c.center_id=%s ORDER BY c.id,d.block_date""",(center_id,)).fetchall()
    totals = {}
    for capture,source,day,count in rows:
        key = (capture,source,period_start(day,period))
        totals[key] = totals.get(key,0)+int(count)
    return [dict(capture_id=c,source_id=s,period_start=d.isoformat(),candidate_lines=n,
                 coverage="unknown",identity="unverified",attribution="block_end")
            for (c,s,d),n in sorted(totals.items())]

def historical_hours(conn, center_id):
    if conn.execute("SELECT current_database(), current_user").fetchone() != ("bowlingintelligencehub","bih_app"):
        raise ValueError("Unexpected database or role")
    rows = conn.execute("""SELECT c.id,h.block_hour_local,h.candidate_lines
        FROM historical_captures c JOIN historical_hourly_counts h ON h.capture_id=c.id
        WHERE c.center_id=%s ORDER BY c.id,h.block_hour_local""",(center_id,)).fetchall()
    return [dict(capture_id=c,block_hour_local=h.isoformat(),candidate_lines=n,
                 coverage="unknown",identity="unverified") for c,h,n in rows]
