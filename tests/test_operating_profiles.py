from datetime import date
import pytest
from test_ingest_integration import database
from bih.operating_profiles import save_profile_day, resolve_profile

def test_effective_dates(database):
    conn,c,s=database
    a,b=date(2025,1,1),date(2025,6,1)
    assert resolve_profile(conn,c,a)=={}
    save_profile_day(conn,c,a,0,16,"possible")
    save_profile_day(conn,c,b,0,18,"none")
    save_profile_day(conn,c,b,5,None,"unknown")
    assert resolve_profile(conn,c,a)[0]["opening_hour"]==16
    assert resolve_profile(conn,c,b)[0]["league_status"]=="none"
    assert resolve_profile(conn,c,b)[5]["opening_hour"] is None
    other=conn.execute("INSERT INTO centers(name,timezone) VALUES ('synthetic-profile-other','America/Chicago') RETURNING id").fetchone()[0]
    assert resolve_profile(conn,other,b)=={}

@pytest.mark.parametrize("day,hour,status",[(7,16,"none"),(0,24,"none"),(0,16,"invalid")])
def test_invalid(day,hour,status):
    with pytest.raises(ValueError):
        save_profile_day(None,1,date(2025,1,1),day,hour,status)
