"""Persistent center reporting preferences."""
from bih.pricing import guard

def load_cutoff(conn, center_id):
    guard(conn)
    row = conn.execute("SELECT cutoff_hour FROM center_reporting_settings WHERE center_id=%s",(center_id,)).fetchone()
    return row[0] if row else 0

def save_cutoff(conn, center_id, cutoff):
    if type(cutoff) is not int or not 0 <= cutoff <= 23:
        raise ValueError("Cutoff must be an integer hour from 0 to 23")
    guard(conn)
    conn.execute("""INSERT INTO center_reporting_settings(center_id,cutoff_hour)
        VALUES (%s,%s) ON CONFLICT(center_id) DO UPDATE SET cutoff_hour=EXCLUDED.cutoff_hour""",(center_id,cutoff))
