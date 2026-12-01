"""Import explicitly selected local historical captures; no network access."""
import argparse
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo
import psycopg
from bih.historical import summarize
from bih.historical_store import store_capture

def import_files(conn, center, timezone, source, captures, year):
    ZoneInfo(timezone)
    with conn.transaction():
        if conn.execute("SELECT current_database(), current_user").fetchone() != ("bowlingintelligencehub","bih_app"):
            raise ValueError("Unexpected database or role")
        conn.execute("SELECT pg_advisory_xact_lock(19462026)")
        rows = conn.execute("SELECT id,timezone FROM centers WHERE name=%s",(center,)).fetchall()
        if len(rows)>1 or (rows and rows[0][1]!=timezone):
            raise ValueError("Ambiguous center or timezone mismatch")
        center_id = rows[0][0] if rows else conn.execute("INSERT INTO centers(name,timezone) VALUES (%s,%s) RETURNING id",(center,timezone)).fetchone()[0]
        conn.execute("INSERT INTO data_sources(name) VALUES (%s) ON CONFLICT(name) DO NOTHING",(source,))
        source_id = conn.execute("SELECT id FROM data_sources WHERE name=%s",(source,)).fetchone()[0]
        return [store_capture(conn,center_id,source_id,content,year) for content in captures]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("captures", nargs="+", type=Path)
    p.add_argument("--center", required=True)
    p.add_argument("--timezone", required=True)
    p.add_argument("--source", default="LaneTalk historical text")
    p.add_argument("--year", required=True, type=int)
    p.add_argument("--commit", action="store_true")
    args = p.parse_args()
    ZoneInfo(args.timezone)
    captures = [path.read_text(encoding="utf-8-sig") for path in args.captures]
    previews = [summarize(content,args.year) for content in captures]
    if any(not r["accepted_records"] or r["rejected_records"] for r in previews):
        p.error("Capture contains rejected records or no validated records")
    if args.commit:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            results = import_files(conn,args.center,args.timezone,args.source,captures,args.year)
    else:
        results = previews
    print(json.dumps({"mode":"commit" if args.commit else "preview","results":results},indent=2))

if __name__ == "__main__":
    main()
