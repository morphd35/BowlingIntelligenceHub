"""Opt-in PostgreSQL tests; synthetic rows always rolled back."""
import os
import uuid
import psycopg
import pytest
from bih.ingest import ingest_lanetalk

@pytest.fixture
def database():
    if os.getenv("BIH_TEST_POSTGRES") != "1":
        pytest.skip("Opt in with BIH_TEST_POSTGRES=1")
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        try:
            assert conn.execute("SELECT current_database(), current_user").fetchone() == ("bowlingintelligencehub","bih_app")
            token = str(uuid.uuid4())
            center = conn.execute("INSERT INTO centers(name,timezone) VALUES (%s,'America/Chicago') RETURNING id", ("synthetic-"+token,)).fetchone()[0]
            source = conn.execute("INSERT INTO data_sources(name) VALUES (%s) RETURNING id", ("synthetic-"+token,)).fetchone()[0]
            yield conn,center,source
        finally:
            conn.rollback()

def block(ids):
    return dict(blockId="synthetic",gameIds=ids,gameScores=[100]*len(ids),totalScore=100*len(ids),modified=1700000000)

def test_overlap(database):
    conn,c,s = database
    assert ingest_lanetalk(conn,c,s,[block([1,2,3])])["new_games"] == 3
    assert ingest_lanetalk(conn,c,s,[block([2,3,4])])["new_games"] == 1
    assert conn.execute("SELECT count(*) FROM bowling_games WHERE center_id=%s",(c,)).fetchone()[0] == 4
    assert conn.execute("SELECT count(*) FROM game_observations o JOIN bowling_games g ON g.id=o.game_id WHERE g.center_id=%s",(c,)).fetchone()[0] == 6

def test_invalid_page(database):
    conn,c,s = database
    with pytest.raises(ValueError):
        ingest_lanetalk(conn,c,s,[block([1]),block([2,2])])
    assert conn.execute("SELECT count(*) FROM collection_runs WHERE center_id=%s",(c,)).fetchone()[0] == 0

def test_database_failure_rolls_back(database):
    conn,c,s = database
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        ingest_lanetalk(conn,c,-1,[block([1])])
    assert conn.execute("SELECT count(*) FROM collection_runs WHERE center_id=%s",(c,)).fetchone()[0] == 0
