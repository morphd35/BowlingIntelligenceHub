"""Effective-dated pricing; explicit scope, no implicit league fallback."""
from datetime import date
from bih.revenue import amount, count

def guard(conn):
    if conn.execute("SELECT current_database(), current_user").fetchone() != ("bowlingintelligencehub","bih_app"):
        raise ValueError("Unexpected database or role")

def add_price(conn, center_id, activity_type, scope, effective_from,
              session_fee, games_per_session, evidence_status, evidence_note):
    fee = amount(session_fee)
    if fee != fee.quantize(__import__("decimal").Decimal("0.01")) or not count(games_per_session):
        raise ValueError("Invalid price precision or session length")
    with conn.transaction():
        guard(conn)
        return conn.execute("""INSERT INTO pricing_models
            (center_id,activity_type,scope,effective_from,session_fee,games_per_session,evidence_status,evidence_note)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
            (center_id,activity_type,scope,effective_from,fee,games_per_session,evidence_status,evidence_note)).fetchone()[0]

def resolve_price(conn, center_id, activity_type, scope, as_of):
    guard(conn)
    row = conn.execute("""SELECT id,effective_from,session_fee,games_per_session,evidence_status,evidence_note
        FROM pricing_models WHERE center_id=%s AND activity_type=%s AND scope=%s AND effective_from<=%s
        ORDER BY effective_from DESC LIMIT 1""",(center_id,activity_type,scope,as_of)).fetchone()
    return dict(zip(("id","effective_from","session_fee","games_per_session","evidence_status","evidence_note"),row)) if row else None
