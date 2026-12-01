from datetime import date,time
from bih.league_schedules import regular_session,resolve_sessions

def schedule(id=1, recurrence=1):
    return dict(id=id,weekday=3,effective_from=date(2026,11,19),
        effective_until=date(2027,1,31),recurrence_weeks=recurrence,
        start_local=time(18,30),team_count=10,bowlers_per_team=4,games_per_session=3)

def test_simultaneous():
    rows=resolve_sessions([schedule(),schedule(2)],[],date(2026,11,19))
    assert len(rows)==2
    assert all(r["expected_games"]==120 for r in rows)

def test_holiday():
    day=date(2026,11,26)
    e=dict(schedule_id=1,session_date=day,action="cancelled",replacement_date=None)
    assert [r["id"] for r in resolve_sessions([schedule(),schedule(2)],[e],day)]==[2]

def test_reschedule():
    day=date(2026,11,26)
    replacement=date(2026,11,27)
    e=dict(schedule_id=1,session_date=day,action="rescheduled",replacement_date=replacement)
    assert not resolve_sessions([schedule()],[e],day)
    assert resolve_sessions([schedule()],[e],replacement)[0]["session_kind"]=="rescheduled"

def test_recurrence_and_end():
    s=schedule(recurrence=2)
    assert regular_session(s,date(2026,11,19))
    assert not regular_session(s,date(2026,11,26))
    assert regular_session(s,date(2026,12,3))
    assert not regular_session(s,date(2027,2,11))

def test_extra_unknown_participation():
    s=schedule()
    s["team_count"]=None
    day=date(2026,11,20)
    e=dict(schedule_id=1,session_date=day,action="extra",replacement_date=None)
    assert resolve_sessions([s],[e],day)[0]["expected_games"] is None
