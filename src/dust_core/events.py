from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timezone


class EventType(Enum):
    """Types of events emitted by the DUST runtime."""

    STARTED = "started"
    STOPPED = "stopped"
    ERROR = "error"
    RECOVERED = "recovered"


@dataclass(frozen=True)
class DUSTEvent:
    """Immutable event describing something that happened in DUST."""

    event_type: EventType
    message: str
    timestamp: datetime