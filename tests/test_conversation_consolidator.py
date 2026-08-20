from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from dust_core.conversation_archive import ConversationArchive
from dust_core.conversation_consolidator import (
    ConversationConsolidator,
)


IST = ZoneInfo("Asia/Kolkata")


def test_before_one_am_nothing_is_eligible(tmp_path: Path):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="Hello",
        timestamp=datetime(
            2026,
            8,
            20,
            18,
            0,
            tzinfo=timezone.utc,
        ),
    )

    consolidator = ConversationConsolidator(archive)

    now = datetime(
        2026,
        8,
        21,
        0,
        59,
        tzinfo=IST,
    )

    assert consolidator.eligible_periods(now) == ()


def test_at_one_am_previous_day_is_eligible(tmp_path: Path):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="Hello",
        timestamp=datetime(
            2026,
            8,
            20,
            18,
            0,
            tzinfo=timezone.utc,
        ),
    )

    consolidator = ConversationConsolidator(archive)

    now = datetime(
        2026,
        8,
        21,
        1,
        0,
        tzinfo=IST,
    )

    assert consolidator.eligible_periods(now) == (
        date(2026, 8, 20),
    )


def test_multiple_days_become_eligible_after_downtime(
    tmp_path: Path,
):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="Day one",
        timestamp=datetime(
            2026,
            8,
            19,
            18,
            0,
            tzinfo=timezone.utc,
        ),
    )

    archive.append(
        session_id="session-2",
        role="user",
        content="Day two",
        timestamp=datetime(
            2026,
            8,
            20,
            18,
            0,
            tzinfo=timezone.utc,
        ),
    )

    archive.append(
        session_id="session-3",
        role="user",
        content="Today",
        timestamp=datetime(
            2026,
            8,
            21,
            6,
            0,
            tzinfo=timezone.utc,
        ),
    )

    consolidator = ConversationConsolidator(archive)

    now = datetime(
        2026,
        8,
        23,
        10,
        0,
        tzinfo=IST,
    )

    assert consolidator.eligible_periods(now) == (
    date(2026, 8, 19),
    date(2026, 8, 20),
    date(2026, 8, 21),
)
    


def test_current_day_is_never_eligible(tmp_path: Path):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="Today",
        timestamp=datetime(
            2026,
            8,
            21,
            6,
            0,
            tzinfo=timezone.utc,
        ),
    )

    consolidator = ConversationConsolidator(archive)

    now = datetime(
        2026,
        8,
        21,
        10,
        0,
        tzinfo=IST,
    )

    assert consolidator.is_period_eligible(
        date(2026, 8, 21),
        now,
    ) is False


def test_naive_current_time_is_rejected(tmp_path: Path):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    consolidator = ConversationConsolidator(archive)

    naive_now = datetime(
        2026,
        8,
        21,
        10,
        0,
    )

    try:
        consolidator.eligible_periods(naive_now)
        assert False
    except ValueError:
        pass