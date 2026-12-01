from test_ingest_integration import database
from bih.import_historical import import_files
from test_historical_store import SAMPLE
import pytest

def test_batch_repeat(database):
    conn,c,s = database
    name = conn.execute("SELECT name FROM centers WHERE id=%s",(c,)).fetchone()[0]
    source = conn.execute("SELECT name FROM data_sources WHERE id=%s",(s,)).fetchone()[0]
    a = import_files(conn,name,"America/Chicago",source,[SAMPLE,SAMPLE],2026)
    assert [r["inserted"] for r in a] == [True,False]

def test_batch_rollback(database):
    conn,c,s = database
    name = conn.execute("SELECT name FROM centers WHERE id=%s",(c,)).fetchone()[0]
    source = conn.execute("SELECT name FROM data_sources WHERE id=%s",(s,)).fetchone()[0]
    with pytest.raises(ValueError):
        import_files(conn,name,"America/Chicago",source,[SAMPLE,""],2026)
    assert conn.execute("SELECT count(*) FROM historical_captures WHERE center_id=%s",(c,)).fetchone()[0] == 0
