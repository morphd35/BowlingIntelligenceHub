from decimal import Decimal
import pytest
from bih.revenue import activity_estimate, contractual_estimate

def test_session_rate_not_rounded_early():
    r = activity_estimate(408,1,"18.25",3,5)
    assert r["total_revenue"] == Decimal("2482.00")
    assert not r["actual_revenue"]

def test_mixed_activity():
    r = activity_estimate(120,"0.75",18,3,4)
    assert r["league_revenue"] == Decimal("540.00")
    assert r["recreational_revenue"] == Decimal("120.00")
    assert r["total_revenue"] == Decimal("660.00")

def test_contractual_independent_of_activity():
    assert contractual_estimate(136,"18.25")["total_revenue"] == Decimal("2482.00")

@pytest.mark.parametrize("args", [(-1,1,18,3,5),(1,1.1,18,3,5),(1,1,18,0,5),(1,1,-18,3,5),(1,1,18,3,"NaN")])
def test_invalid(args):
    with pytest.raises(ValueError):
        activity_estimate(*args)
