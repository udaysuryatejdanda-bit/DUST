from datetime import date
from pathlib import Path

import pytest

from dust_core.conversation_consolidation_store import (
    ConversationConsolidationStore,
)


def test_consolidation_store_add_and_contains(
    tmp_path: Path,
):
    path = tmp_path / "consolidation.json"

    store = ConversationConsolidationStore.load_or_create(path)

    period = date(2026, 8, 20)

    assert store.contains(period) is False

    store.add(period)

    assert store.contains(period) is True


def test_consolidation_store_lists_dates_in_order(
    tmp_path: Path,
):
    path = tmp_path / "consolidation.json"

    store = ConversationConsolidationStore.load_or_create(path)

    store.add(date(2026, 8, 22))
    store.add(date(2026, 8, 20))
    store.add(date(2026, 8, 21))

    assert store.list_dates() == (
        date(2026, 8, 20),
        date(2026, 8, 21),
        date(2026, 8, 22),
    )


def test_consolidation_store_persists(
    tmp_path: Path,
):
    path = tmp_path / "consolidation.json"

    store = ConversationConsolidationStore.load_or_create(path)

    store.add(date(2026, 8, 20))
    store.add(date(2026, 8, 21))
    store.save()

    loaded = ConversationConsolidationStore.load(path)

    assert loaded.list_dates() == (
        date(2026, 8, 20),
        date(2026, 8, 21),
    )


def test_consolidation_store_remove(
    tmp_path: Path,
):
    path = tmp_path / "consolidation.json"

    store = ConversationConsolidationStore.load_or_create(path)

    period = date(2026, 8, 20)

    store.add(period)
    assert store.contains(period) is True

    store.remove(period)

    assert store.contains(period) is False


def test_consolidation_store_rejects_unsupported_schema(
    tmp_path: Path,
):
    path = tmp_path / "consolidation.json"

    path.write_text(
        '{"schema_version": 999, "consolidated_dates": []}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        ConversationConsolidationStore.load(path)


def test_consolidation_store_missing_file(
    tmp_path: Path,
):
    path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        ConversationConsolidationStore.load(path)