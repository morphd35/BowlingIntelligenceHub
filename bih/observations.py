"""Provider-neutral, privacy-minimized observations."""
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class GameObservation:
    provider_game_id: str
    completed_at: datetime | None = None

@dataclass(frozen=True)
class BlockObservation:
    provider_block_id: str
    modified_at: datetime
    games: tuple[GameObservation, ...]
