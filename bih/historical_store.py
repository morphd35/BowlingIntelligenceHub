"""Persist capture-scoped aggregates, never raw records or inferred identities."""
import hashlib
from bih.historical import summarize

def store_capture(conn, center_id, source_id, text, year):
    result = summarize(text, year)
    if not result["accepted_records"]:
        raise ValueError("No validated records")
    fingerprint = hashlib.sha256(text.encode("utf-8")).hexdigest()
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user")
            if cur.fetchone() != ("bowlingintelligencehub", "bih_app"):
                raise ValueError("Unexpected database or role")
            cur.execute("""INSERT INTO historical_captures
                (center_id,source_id,fingerprint,assumed_year,accepted_records,rejected_records)
                VALUES (%s,%s,%s,%s,%s,%s)
                ON CONFLICT(center_id,source_id,fingerprint,assumed_year) DO NOTHING RETURNING id""",
                (center_id,source_id,fingerprint,year,result["accepted_records"],result["rejected_records"]))
            row = cur.fetchone()
            if row is None:
                cur.execute("SELECT id FROM historical_captures WHERE center_id=%s AND source_id=%s AND fingerprint=%s AND assumed_year=%s",(center_id,source_id,fingerprint,year))
                return {"capture_id":cur.fetchone()[0],"inserted":False,"coverage":"unknown","identity":"unverified"}
            capture_id = row[0]
            cur.executemany("INSERT INTO historical_hourly_counts(capture_id,block_hour_local,candidate_lines) VALUES (%s,%s,%s)",
                [(capture_id,h,n) for h,n in result["lines_by_block_hour"].items()])
    return {"capture_id":capture_id,"inserted":True,"coverage":"unknown","identity":"unverified","candidate_lines":result["candidate_lines"]}
