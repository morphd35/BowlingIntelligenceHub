from datetime import date
import pytest
from bih.reporting import reporting_date, report_from_hours

@pytest.mark.parametrize("stamp,cutoff,expected",[
    ("2026-01-01T03:00:00",4,date(2025,12,31)),
    ("2026-01-01T04:00:00",4,date(2026,1,1)),
    ("2026-01-01T00:00:00",0,date(2026,1,1)),
])
def test_boundary(stamp,cutoff,expected):
    assert reporting_date(stamp,cutoff)==expected

def test_invalid_cutoff():
    with pytest.raises(ValueError):
        reporting_date("2026-01-01T00:00:00",24)

@pytest.mark.parametrize("period",["day","week","month","quarter"])
def test_preserve_capture_totals(period):
    hours=[dict(capture_id=c,block_hour_local=t,candidate_lines=n)
           for c,t,n in [(1,"2026-01-01T03:00:00",4),(1,"2025-12-31T23:00:00",5),(2,"2026-01-01T03:00:00",7)]]
    rows=report_from_hours(hours,period,4,{1:1,2:1})
    assert len(rows)==2
    assert [r["candidate_lines"] for r in rows]==[9,7]
    assert all(r["period_start"].startswith("2025") for r in rows)
