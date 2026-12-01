from bih.inspect_capture import inspect_capture

STAMP = "Thursday, Aug 06, 9:01 PM"

def test_counts_lines_not_records():
    result = inspect_capture(f"Player A\nTeam A\n{STAMP}\n100\n200\nTOTAL\n300\nPlayer B\n{STAMP}\n150\nTOTAL\n150")
    assert result["timestamp_records"] == 2
    assert result["candidate_lines"] == 3
    assert result["coverage"] == "unknown"

def test_reject_invalid_and_unknown():
    result = inspect_capture(f"{STAMP}\n301\nTOTAL\n301\n{STAMP}\n100\nTOTAL\n99\n{STAMP}\nUnknown")
    assert result["candidate_lines"] == 0
    assert sum(result["rejected"].values()) == 3

def test_preserve_identical_observations():
    result = inspect_capture((STAMP + "\n0\nTOTAL\n0\n") * 2)
    assert result["candidate_lines"] == 2
    assert result["deduplication"] == "not_verified"
