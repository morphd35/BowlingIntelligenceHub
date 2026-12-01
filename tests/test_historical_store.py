from test_ingest_integration import database
from bih.historical_store import store_capture
import pytest

SAMPLE = "Thursday, Oct 29, 9:01 PM\n100\n200\nTOTAL\n300\n"

def test_capture_idempotence(database):
    conn,c,s = database
    a = store_capture(conn,c,s,SAMPLE,2026)
    b = store_capture(conn,c,s,SAMPLE,2026)
    assert a["inserted"] and not b["inserted"]
    assert a["capture_id"] == b["capture_id"]
    assert conn.execute("SELECT candidate_lines FROM historical_daily_counts WHERE capture_id=%s",(a["capture_id"],)).fetchone()[0] == 2

def test_overlapping_captures_stay_separate(database):
    conn,c,s = database
    a = store_capture(conn,c,s,SAMPLE,2026)
    b = store_capture(conn,c,s,SAMPLE+"\n",2026)
    assert a["capture_id"] != b["capture_id"]
    assert conn.execute("SELECT count(*) FROM historical_captures WHERE center_id=%s",(c,)).fetchone()[0] == 2

def test_empty_capture_rejected(database):
    conn,c,s = database
    with pytest.raises(ValueError):
        store_capture(conn,c,s,"",2026)
    assert conn.execute("SELECT count(*) FROM historical_captures WHERE center_id=%s",(c,)).fetchone()[0] == 0
