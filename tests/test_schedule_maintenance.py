from datetime import date,time
import pytest
from test_ingest_integration import database
from bih.league_schedules import add_schedule,save_exception,remove_exception,list_schedules,list_exceptions,resolve_sessions

def test_remove_exception(database):
    conn,c,s=database
    day=date(2026,11,26)
    sid=add_schedule(conn,c,"Synthetic",3,time(18),None,day,None,1,10,4,3,"Synthetic",None)
    save_exception(conn,c,sid,day,"cancelled",None,"Holiday")
    assert not resolve_sessions(list_schedules(conn,c),list_exceptions(conn,c),day)
    other=conn.execute("INSERT INTO centers(name,timezone) VALUES ('synthetic-maintenance','America/Chicago') RETURNING id").fetchone()[0]
    with pytest.raises(ValueError):
        remove_exception(conn,other,sid,day)
    assert remove_exception(conn,c,sid,day)
    assert not remove_exception(conn,c,sid,day)
    assert resolve_sessions(list_schedules(conn,c),list_exceptions(conn,c),day)[0]["expected_games"]==120
