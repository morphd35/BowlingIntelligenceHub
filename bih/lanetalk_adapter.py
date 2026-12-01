"""Offline adapter only. No network requests or credentials."""
from datetime import datetime, timezone
from bih.observations import BlockObservation, GameObservation

def parse_block(record):
    if not isinstance(record, dict):
        raise ValueError("Expected object")
    block = record.get("blockId")
    ids = record.get("gameIds")
    scores = record.get("gameScores")
    total = record.get("totalScore")
    modified = record.get("modified")
    if not isinstance(block, str) or not block.strip():
        raise ValueError("Invalid block identity")
    if not isinstance(ids, list) or not ids or any(type(i) is not int or i <= 0 for i in ids):
        raise ValueError("Invalid game identities")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate game identities in block")
    if not isinstance(scores, list) or len(scores) != len(ids) or any(type(s) is not int or not 0 <= s <= 300 for s in scores):
        raise ValueError("Invalid scores or array lengths")
    if type(total) is not int or total != sum(scores):
        raise ValueError("Invalid total")
    if type(modified) is not int or modified <= 0:
        raise ValueError("Invalid modified timestamp")
    try:
        stamp = datetime.fromtimestamp(modified, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        raise ValueError("Invalid modified timestamp") from None
    return BlockObservation(block, stamp, tuple(GameObservation(str(i)) for i in ids))

def parse_page(payload):
    if not isinstance(payload, list):
        raise ValueError("Expected completed-record array")
    return tuple(parse_block(record) for record in payload)
