import pytest
from test_ingest_integration import database
from bih.reporting_settings import load_cutoff, save_cutoff

def test_cutoff_roundtrip(database):
    conn,c,s = database
    assert load_cutoff(conn,c)==0
    save_cutoff(conn,c,4)
    assert load_cutoff(conn,c)==4
    other=conn.execute("INSERT INTO centers(name,timezone) VALUES ('synthetic-cutoff-other','America/Chicago') RETURNING id").fetchone()[0]
    assert load_cutoff(conn,other)==0
    save_cutoff(conn,c,0)
    assert load_cutoff(conn,c)==0

@pytest.mark.parametrize("value",[-1,24,True,4.5])
def test_invalid_cutoff(value):
    with pytest.raises(ValueError):
        save_cutoff(None,1,value)
