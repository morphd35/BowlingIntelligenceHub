"""Summarize displayed record timestamps without exposing player data."""
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from bih.inspect_capture import STAMP

def inspect_window(text, year):
    stamps = []
    for line in text.splitlines():
        line = line.strip()
        if STAMP.fullmatch(line):
            value = datetime.strptime(f"{year} {line}", "%Y %A, %b %d, %I:%M %p")
            stamps.append(value)
    daily = Counter(t.date().isoformat() for t in stamps)
    hourly = Counter(t.strftime("%Y-%m-%d %H:00") for t in stamps)
    return {
        "assumed_year": year,
        "record_count": len(stamps),
        "earliest_displayed": min(stamps).isoformat() if stamps else None,
        "latest_displayed": max(stamps).isoformat() if stamps else None,
        "ascending": all(a <= b for a,b in zip(stamps, stamps[1:])),
        "descending": all(a >= b for a,b in zip(stamps, stamps[1:])),
        "records_by_date": dict(sorted(daily.items())),
        "records_by_displayed_hour": dict(sorted(hourly.items())),
        "coverage": "unknown",
        "timestamp_semantics": "unverified",
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path)
    p.add_argument("--year", type=int, required=True)
    args = p.parse_args()
    print(json.dumps(inspect_window(args.capture.read_text(encoding="utf-8-sig"), args.year), indent=2))

if __name__ == "__main__":
    main()
