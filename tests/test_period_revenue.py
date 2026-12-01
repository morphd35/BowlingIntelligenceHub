from decimal import Decimal
import pytest
from bih.revenue import period_estimates

def test_fractional_free_and_capture_isolation():
    rows=[dict(capture_id=1,candidate_lines=3),dict(capture_id=2,candidate_lines=3)]
    result=period_estimates(rows,"0.5","0.5",18,3,8)
    assert [r["capture_id"] for r in result]==[1,2]
    assert all(r["total_revenue"]==Decimal("10.50") for r in result)
    assert result[0]["expected_complimentary_games"]==Decimal("1.5")
    assert result[0]["revenue_per_game"]==Decimal("3.50")
    assert not result[0]["actual_revenue"]

def test_zero_and_free():
    rows=[dict(candidate_lines=0),dict(candidate_lines=5)]
    result=period_estimates(rows,1,1,18,3,8)
    assert result[0]["revenue_per_game"] is None
    assert result[1]["total_revenue"]==0

@pytest.mark.parametrize("share,free,games",[(2,0,3),(0,2,3),(0,0,0)])
def test_invalid(share,free,games):
    with pytest.raises(ValueError):
        period_estimates([],share,free,18,games,8)
