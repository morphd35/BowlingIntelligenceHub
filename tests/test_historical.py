from bih.historical import summarize

def test_grouped_lines_not_records():
    text = "Thursday, Oct 29, 9:01 PM\n100\n200\nTOTAL\n300\nFriday, Oct 30, 12:01 AM\n150\nTOTAL\n150"
    result = summarize(text, 2026)
    assert result["lines_by_block_date"] == {"2026-10-29":2,"2026-10-30":1}
    assert result["lines_by_block_hour"]["2026-10-29 21:00"] == 2
    assert result["identity"] == "unverified"
    assert result["coverage"] == "unknown"

def test_reject_invalid_total_and_weekday():
    text = "Thursday, Oct 29, 9:01 PM\n100\nTOTAL\n99\nMonday, Oct 29, 9:01 PM\n100\nTOTAL\n100"
    assert summarize(text, 2026)["rejected_records"] == 2

def test_no_invented_identity():
    text = "Thursday, Oct 29, 9:01 PM\n100\nTOTAL\n100\n"
    assert summarize(text*2, 2026)["candidate_lines"] == 2
