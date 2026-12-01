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

def reporting_date(block_hour_local, cutoff=0):
    """Attribute a local wall-clock bucket to a reporting date."""
    from datetime import datetime
    if type(cutoff) is not int or not 0 <= cutoff <= 23:
        raise ValueError("Cutoff must be an integer hour from 0 to 23")
    return (datetime.fromisoformat(block_hour_local) - timedelta(hours=cutoff)).date()

def report_from_hours(hours, period, cutoff, sources):
    """Aggregate only within each capture, retaining source identity."""
    totals = {}
    for h in hours:
        c = h["capture_id"]
        day = period_start(reporting_date(h["block_hour_local"],cutoff),period)
        totals[c,day] = totals.get((c,day),0) + h["candidate_lines"]
    return [dict(capture_id=c,source_id=sources[c],period_start=d.isoformat(),
                 candidate_lines=n,coverage="unknown",identity="unverified",
                 attribution="block_end",cutoff_hour=cutoff)
            for (c,d),n in sorted(totals.items())]
