from datetime import datetime, date, timezone, timedelta
from pathlib import Path
import pytest

from dust_core.conversation_archive import (
    ConversationArchive,
)

IST = timezone(timedelta(hours=5, minutes=30))


def test_archive_appends_and_reads_messages(tmp_path: Path):
    path = tmp_path / "conversation_archive.jsonl"

    archive = ConversationArchive(path)

    timestamp = datetime(
        2026,
        8,
        20,
        14,
        30,
        tzinfo=timezone.utc,
    )

    message = archive.append(
        session_id="session-1",
        role="user",
        content="My name is Surya.",
        timestamp=timestamp,
    )

    assert message.session_id == "session-1"
    assert message.role == "user"
    assert message.content == "My name is Surya."

    messages = archive.get_for_date(
        date(2026, 8, 20)
    )

    assert len(messages) == 1
    assert messages[0].content == "My name is Surya."


def test_archive_groups_messages_by_ist_calendar_day(
    tmp_path: Path,
):
    path = tmp_path / "conversation_archive.jsonl"

    archive = ConversationArchive(path)

    from datetime import timezone

    first = datetime(
        2026,
        8,
        19,
        18,
        30,
        tzinfo=timezone.utc,
    )

    second = datetime(
        2026,
        8,
        19,
        19,
        0,
        tzinfo=timezone.utc,
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="First",
        timestamp=first,
    )

    archive.append(
        session_id="session-1",
        role="assistant",
        content="Second",
        timestamp=second,
    )

    messages = archive.get_for_date(
        date(2026, 8, 20)
    )

    assert len(messages) == 2


def test_archive_lists_dates(tmp_path: Path):
    path = tmp_path / "conversation_archive.jsonl"

    archive = ConversationArchive(path)

    from datetime import timezone

    archive.append(
        session_id="session-1",
        role="user",
        content="Yesterday",
        timestamp=datetime(
            2026,
            8,
            19,
            20,
            0,
            tzinfo=timezone.utc,
        ),
    )

    archive.append(
        session_id="session-2",
        role="user",
        content="Today",
        timestamp=datetime(
            2026,
            8,
            20,
            20,
            0,
            tzinfo=timezone.utc,
        ),
    )

    assert archive.list_dates() == (
        date(2026, 8, 20),
        date(2026, 8, 21),
    )


def test_archive_rejects_invalid_message(tmp_path: Path):
    archive = ConversationArchive(
        tmp_path / "conversation_archive.jsonl"
    )

    with pytest.raises(ValueError):
        archive.append(
            session_id="",
            role="user",
            content="Hello",
        )

    with pytest.raises(ValueError):
        archive.append(
            session_id="session-1",
            role="",
            content="Hello",
        )

    with pytest.raises(ValueError):
        archive.append(
            session_id="session-1",
            role="user",
            content="",
        )


def test_archive_requires_timezone_aware_timestamp(
    tmp_path: Path,
):
    archive = ConversationArchive(
        tmp_path / "conversation_archive.jsonl"
    )

    with pytest.raises(ValueError):
        archive.append(
            session_id="session-1",
            role="user",
            content="Hello",
            timestamp=datetime(
                2026,
                8,
                20,
                12,
                0,
            ),
        )