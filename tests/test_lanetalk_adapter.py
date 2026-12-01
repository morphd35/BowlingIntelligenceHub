import pytest
from bih.lanetalk_adapter import parse_block, parse_page

def sample():
    return dict(blockId="synthetic-block", gameIds=[1,2,3], gameScores=[100,120,130], totalScore=350, modified=1700000000, playerName="Synthetic Person")

def test_parse_privacy_and_timestamp():
    block = parse_block(sample())
    assert [g.provider_game_id for g in block.games] == ["1","2","3"]
    assert all(g.completed_at is None for g in block.games)
    assert block.modified_at.utcoffset().total_seconds() == 0
    assert "Synthetic Person" not in repr(block)

@pytest.mark.parametrize("changes", [
    {"gameIds":[1,1,3]}, {"gameIds":[True,2,3]}, {"gameScores":[100]},
    {"totalScore":0}, {"modified":True}, {"blockId":""}, {"gameScores":[301,120,130]}
])
def test_reject_invalid(changes):
    with pytest.raises(ValueError):
        parse_block(sample() | changes)

def test_page():
    assert parse_page([]) == ()
    assert len(parse_page([sample(),sample()])) == 2
    with pytest.raises(ValueError):
        parse_page({"code":401})
