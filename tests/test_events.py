from datetime import datetime, timezone

from dust_core.events import DUSTEvent, EventType


def test_dust_event():
    timestamp = datetime.now(timezone.utc)

    event = DUSTEvent(
        event_type=EventType.STARTED,
        message="DUST runtime started",
        timestamp=timestamp,
    )

    assert event.event_type == EventType.STARTED
    assert event.message == "DUST runtime started"
    assert event.timestamp == timestamp