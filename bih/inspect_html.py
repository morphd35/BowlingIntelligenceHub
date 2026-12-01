"""Inspect HTML structure without emitting attribute values or personal data."""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path

class Probe(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.attributes = Counter()
        self.data_attributes = Counter()
        self.script_types = Counter()
        self.link_patterns = Counter()

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        for key, value in attrs:
            self.attributes[key] += 1
            if key.startswith("data-"):
                self.data_attributes[key] += 1
            if tag == "script" and key == "type":
                self.script_types[value if value in ("application/json", "application/ld+json", "module", "text/javascript") else "other"] += 1
            if key == "href" and value:
                for token in ("game", "score", "series", "lane", "player"):
                    if token in value.lower():
                        self.link_patterns[token] += 1

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path)
    args = p.parse_args()
    probe = Probe()
    probe.feed(args.capture.read_text(encoding="utf-8-sig"))
    print(json.dumps({"tags": dict(probe.tags), "attributes": dict(probe.attributes), "data_attributes": dict(probe.data_attributes), "script_types": dict(probe.script_types), "link_patterns": dict(probe.link_patterns)}, indent=2))

if __name__ == "__main__":
    main()
