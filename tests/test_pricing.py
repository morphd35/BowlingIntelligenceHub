from datetime import date
from decimal import Decimal
from test_ingest_integration import database
from bih.pricing import add_price, resolve_price

def test_effective_dates(database):
    conn,c,_=database
    for day,fee in [(date(2026,1,1),"18.00"),(date(2026,9,1),"20.00")]:
        add_price(conn,c,"league","synthetic",day,fee,3,"documented","Synthetic rules")
    assert resolve_price(conn,c,"league","synthetic",date(2025,12,31)) is None
    assert resolve_price(conn,c,"league","synthetic",date(2026,8,31))["session_fee"]==Decimal("18.00")
    assert resolve_price(conn,c,"league","synthetic",date(2026,9,1))["session_fee"]==Decimal("20.00")

def test_no_implicit_scope_fallback(database):
    conn,c,_=database
    add_price(conn,c,"league","synthetic",date(2026,1,1),18,3,"documented","Synthetic rules")
    assert resolve_price(conn,c,"league","other",date(2026,10,1)) is None
    assert resolve_price(conn,c,"recreational","synthetic",date(2026,10,1)) is None
