"""Offline historical aggregate adapter; never invents game identities."""
from collections import Counter
from datetime import datetime
from bih.inspect_capture import STAMP, NUMBER

def summarize(text: str, year: int):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    daily, hourly = Counter(), Counter()
    accepted = rejected = 0
    for i, line in enumerate(lines):
        if not STAMP.fullmatch(line):
            continue
        j = i + 1
        scores = []
        while j < len(lines) and NUMBER.fullmatch(lines[j]):
            scores.append(int(lines[j]))
            j += 1
        if (not scores or j+1 >= len(lines) or lines[j] != "TOTAL"
                or not lines[j+1].isdigit() or any(s > 300 for s in scores)
                or sum(scores) != int(lines[j+1])):
            rejected += 1
            continue
        try:
            stamp = datetime.strptime(f"{year} {line}", "%Y %A, %b %d, %I:%M %p")
            if stamp.strftime("%A") != line.split(",")[0]:
                raise ValueError("Weekday mismatch")
        except ValueError:
            rejected += 1
            continue
        accepted += 1
        daily[stamp.date().isoformat()] += len(scores)
        hourly[stamp.strftime("%Y-%m-%d %H:00")] += len(scores)
    return {"accepted_records": accepted, "rejected_records": rejected,
            "candidate_lines": sum(daily.values()), "lines_by_block_date": dict(sorted(daily.items())),
            "lines_by_block_hour": dict(sorted(hourly.items())),
            "coverage": "unknown", "identity": "unverified", "assumed_year": year}

def main():
    import argparse
    import json
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path)
    p.add_argument("--year", required=True, type=int)
    args = p.parse_args()
    print(json.dumps(summarize(args.capture.read_text(encoding="utf-8-sig"), args.year), indent=2))

if __name__ == "__main__":
    main()
