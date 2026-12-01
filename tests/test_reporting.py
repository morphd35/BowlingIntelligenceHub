from datetime import date
import pytest
from test_ingest_integration import database
from bih.historical_store import store_capture
from bih.reporting import period_start,historical_report,historical_hours
from test_historical_store import SAMPLE

@pytest.mark.parametrize("period,expected",[("day",date(2026,10,29)),("week",date(2026,10,26)),("month",date(2026,10,1)),("quarter",date(2026,10,1))])
def test_period(period,expected):
    assert period_start(date(2026,10,29),period)==expected

def test_capture_separation(database):
    conn,c,s=database
    store_capture(conn,c,s,SAMPLE,2026)
    store_capture(conn,c,s,SAMPLE+"\n",2026)
    rows=historical_report(conn,c,"month")
    assert len(rows)==2
    assert all(r["candidate_lines"]==2 and r["coverage"]=="unknown" for r in rows)
    assert len(historical_hours(conn,c))==2
