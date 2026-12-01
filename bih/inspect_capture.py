"""Offline structural inspection of an authorized LaneTalk text capture.

No network access, no database writes, no names or scores in output.
Counts are candidate lines, not verified center totals.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

STAMP = re.compile(r"^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), [A-Z][a-z]{2} \d{1,2}, \d{1,2}:\d{2} [AP]M$")
NUMBER = re.compile(r"\d{1,3}")

def inspect_capture(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    stamps = [i for i, line in enumerate(lines) if STAMP.fullmatch(line)]
    counts = Counter()
    rejected = Counter()
    for pos in stamps:
        j = pos + 1
        scores = []
        while j < len(lines) and NUMBER.fullmatch(lines[j]):
            scores.append(int(lines[j]))
            j += 1
        if not scores or j + 1 >= len(lines) or lines[j] != "TOTAL":
            rejected["unrecognized_score_block"] += 1
            continue
        if not lines[j+1].isdigit() or any(s > 300 for s in scores) or sum(scores) != int(lines[j+1]):
            rejected["invalid_total_or_score"] += 1
            continue
        counts[len(scores)] += 1
    return {
        "timestamp_records": len(stamps),
        "recognized_records": sum(counts.values()),
        "candidate_lines": sum(k*v for k,v in counts.items()),
        "records_by_line_count": dict(sorted(counts.items())),
        "rejected": dict(rejected),
        "coverage": "unknown",
        "deduplication": "not_verified",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect_capture(args.capture.read_text(encoding="utf-8-sig")), indent=2))

if __name__ == "__main__":
    main()
