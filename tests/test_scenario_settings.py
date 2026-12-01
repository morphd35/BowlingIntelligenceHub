from test_ingest_integration import database
from bih.scenario_settings import load_settings, save_settings

def test_settings_roundtrip(database):
    conn,c,s = database
    assert load_settings(conn,c) == (0.0,0.0,3,75,0)
    save_settings(conn,c,12.50,4.25,3,60,10)
    assert load_settings(conn,c) == (12.50,4.25,3,60,10)
    save_settings(conn,c,15.0,5.0,4,70,5)
    assert load_settings(conn,c) == (15.0,5.0,4,70,5)
    other = conn.execute("INSERT INTO centers(name,timezone) VALUES ('synthetic-other','America/Chicago') RETURNING id").fetchone()[0]
    assert load_settings(conn,other) == (0.0,0.0,3,75,0)
