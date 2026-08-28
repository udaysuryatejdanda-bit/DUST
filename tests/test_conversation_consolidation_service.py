from datetime import date, datetime, timezone, timedelta
from pathlib import Path

import pytest
from unittest.mock import Mock

from dust_core.conversation_archive import ConversationArchive
from dust_core.conversation_consolidation_service import (
    ConversationConsolidationService,
)
from dust_core.conversation_consolidation_store import ConversationConsolidationStore
from dust_core.conversation_consolidator import (
    ConversationConsolidator,
)
from dust_core.conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)
from dust_core.local_summarizer import LocalConversationSummarizer
from dust_core.brain_manager import BrainManager

IST = timezone(timedelta(hours=5, minutes=30))

def make_brain_manager(ai_component):
    brain_manager = BrainManager()
    brain_manager.register(
        "qwythos",
        ai_component,
    )
    return brain_manager


def build_service(
    tmp_path: Path,
    summarizer: LocalConversationSummarizer,
    brain_manager: BrainManager,
):
    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    consolidator = ConversationConsolidator(
        archive
    )
    consolidation_store = ConversationConsolidationStore.load_or_create(
        tmp_path / "consolidation.json"
)

    memory_store = ConversationMemoryStore.load_or_create(
        tmp_path / "conversation_memories.json"
)

    return ConversationConsolidationService(
        archive=archive,
        consolidator=consolidator,
        summarizer=summarizer,
        memory_store=memory_store,
        consolidation_store=consolidation_store,
            brain_manager=brain_manager,
)


def test_consolidate_period(
    tmp_path: Path,
):
    ai_component = Mock()
    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Worked on DUST.",'
        '"important_facts":["User is Surya."],'
        '"decisions":["Use daily memory."],'
        '"open_topics":["Memory retrieval."]}]}')


    brain_manager = make_brain_manager(
    ai_component
)

    summarizer = LocalConversationSummarizer(
    brain_manager
)

    service = build_service(
    tmp_path,
    summarizer,
    brain_manager,
)

    archive = service._archive

    archive.append(
        session_id="session-1",
        role="user",
        content="My name is Surya.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    memory = service.consolidate_period(
        date(2026, 8, 20)
    )

    assert len(memory) == 1

    unit = memory[0]

    assert isinstance(unit, DailyConversationMemory)
    assert unit.summary == "Worked on DUST."
    assert service.is_consolidated(
        date(2026, 8, 20)
    ) is True

    assert (
    service.memory_store.get_units(
        date(2026, 8, 20)
    )
    == memory
)


def test_consolidate_eligible_processes_only_eligible_days(
    tmp_path: Path,
):
    ai_component = Mock()
    ai_component.generate.return_value =(
    '{"units":[{"order":1,'
    '"message_start":1,'
    '"message_end":1,'
    '"summary":"Daily summary.",'
    '"important_facts":[],"decisions":[],"open_topics":[]}]}'
)

    brain_manager = make_brain_manager(
    ai_component
)

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    archive = service._archive

    archive.append(
        session_id="session-1",
        role="user",
        content="Yesterday",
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
        session_id="session-2",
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

    now = datetime(
        2026,
        8,
        21,
        1,
        0,
        tzinfo=service._consolidator._timezone,
    )

    memories = service.consolidate_eligible(now)

    assert len(memories) == 1
    assert memories[0].period_date == date(2026, 8, 20)

    assert (
        service.is_consolidated(
            date(2026, 8, 21)
        )
        is False
    )


def test_failed_summarization_does_not_mark_period_consolidated(
    tmp_path: Path,
):
    summarizer = Mock(
        spec=LocalConversationSummarizer
    )

    summarizer.summarize.side_effect = RuntimeError(
        "Local model failed."
    )

    brain_manager = BrainManager()

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    service._archive.append(
        session_id="session-1",
        role="user",
        content="Important conversation.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    with pytest.raises(RuntimeError):
        service.consolidate_period(
            date(2026, 8, 20)
        )

    assert service.is_consolidated(
        date(2026, 8, 20)
    ) is False

    assert service.memory_store.get(
        date(2026, 8, 20)
    ) is None


def test_consolidated_period_is_not_reprocessed(
    tmp_path: Path,
):
    ai_component = Mock()
    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Daily summary.",'
        '"important_facts":[],"decisions":[],"open_topics":[]}]}'
    )

    brain_manager = make_brain_manager(
        ai_component
    )

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    service._archive.append(
        session_id="session-1",
        role="user",
        content="Conversation.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    first = service.consolidate_period(
        date(2026, 8, 20)
    )

    second = service.consolidate_period(
        date(2026, 8, 20)
    )

    assert first == second
    assert ai_component.generate.call_count == 1

def test_consolidation_state_survives_service_restart(
    tmp_path,
):
    ai_component = Mock()
    ai_component.generate.return_value = (
    '{"units":[{"order":1,'
    '"message_start":1,'
    '"message_end":1,'
    '"summary":"Daily summary.",'
    '"important_facts":[],"decisions":[],"open_topics":[]}]}'
)

    brain_manager = make_brain_manager(
    ai_component
)

    summarizer = LocalConversationSummarizer(
    brain_manager
)

    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="Conversation.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    consolidation_path = (
        tmp_path / "consolidation.json"
    )

    first_store = ConversationConsolidationStore.load_or_create(
        consolidation_path
    )

    first_memory_store = ConversationMemoryStore.load_or_create(
        tmp_path / "conversation_memories.json"
)

    first_service = ConversationConsolidationService(
        archive=archive,
        consolidator=ConversationConsolidator(archive),
        summarizer=summarizer,
        memory_store=first_memory_store,
        consolidation_store=first_store,
        brain_manager=brain_manager,
    )

    first_service.consolidate_period(
        date(2026, 8, 20)
    )

    second_store = ConversationConsolidationStore.load(
        consolidation_path
    )

    second_memory_store = ConversationMemoryStore.load(
        tmp_path / "conversation_memories.json"
)

    second_service = ConversationConsolidationService(
        archive=archive,
        consolidator=ConversationConsolidator(archive),
        summarizer=summarizer,
        memory_store=second_memory_store,
        consolidation_store=second_store,
        brain_manager=brain_manager,
    )
    

    assert second_service.is_consolidated(
        date(2026, 8, 20)
    ) is True

    assert second_service.eligible_periods(
        datetime(
            2026,
            8,
            21,
            2,
            0,
            tzinfo=IST,
        )
    ) == ()

def test_daily_memory_survives_service_restart(tmp_path: Path):
    ai_component = Mock()
    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Worked on DUST memory.",'
        '"important_facts":["Daily summaries are persistent."],'
        '"decisions":["Keep memory local."],'
        '"open_topics":[]}]} '
    )

    brain_manager = make_brain_manager(
        ai_component
    )

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    archive.append(
        session_id="session-1",
        role="user",
        content="We are building persistent DUST memory.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    memory_path = tmp_path / "conversation_memories.json"
    ledger_path = tmp_path / "consolidation.json"

    first_memory_store = (
        ConversationMemoryStore.load_or_create(memory_path)
    )
    first_ledger = (
        ConversationConsolidationStore.load_or_create(
            ledger_path
        )
    )

    first_service = ConversationConsolidationService(
    archive=archive,
    consolidator=ConversationConsolidator(archive),
    summarizer=summarizer,
    memory_store=first_memory_store,
    consolidation_store=first_ledger,
    brain_manager=brain_manager,
)

    first_service.consolidate_period(
        date(2026, 8, 20)
    )

    second_memory_store = ConversationMemoryStore.load(
        memory_path
    )
    second_ledger = ConversationConsolidationStore.load(
        ledger_path
    )

    assert (
    second_memory_store.get_units(
        date(2026, 8, 20)
    )[0].summary
    == "Worked on DUST memory."
)

    assert second_ledger.contains(
        date(2026, 8, 20)
    ) is True

def test_compression_uses_qwythos_and_restores_qwen(tmp_path):
    ai_component = Mock()
    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Compressed.",'
        '"important_facts":[],"decisions":[],"open_topics":[]}]}'
    )

    brain_manager = BrainManager()
    qwen = Mock()
    qwythos = ai_component

    brain_manager.register("qwen", qwen)
    brain_manager.register("qwythos", qwythos)
    brain_manager.switch_to("qwen")

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    service._archive.append(
        session_id="session-1",
        role="user",
        content="Test compression.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    service.consolidate_period(
        date(2026, 8, 20)
    )

    assert brain_manager.active_id() == "qwen"
    qwythos.generate.assert_called_once()


def test_compression_keeps_qwythos_when_qwythos_was_already_active(
    tmp_path,
):
    ai_component = Mock()
    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Compressed.",'
        '"important_facts":[],"decisions":[],"open_topics":[]}]}'
    )

    brain_manager = BrainManager()
    qwen = Mock()
    qwythos = ai_component

    brain_manager.register("qwen", qwen)
    brain_manager.register("qwythos", qwythos)
    brain_manager.switch_to("qwythos")

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    service._archive.append(
        session_id="session-1",
        role="user",
        content="Test compression.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    service.consolidate_period(
        date(2026, 8, 20)
    )

    assert brain_manager.active_id() == "qwythos"
    qwythos.generate.assert_called_once()


def test_compression_failure_restores_previous_brain(
    tmp_path,
):
    brain_manager = BrainManager()

    qwen = Mock()

    qwythos = Mock()
    qwythos.generate.side_effect = RuntimeError(
        "Compression failed."
    )

    brain_manager.register("qwen", qwen)
    brain_manager.register("qwythos", qwythos)
    brain_manager.switch_to("qwen")

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    service = build_service(
        tmp_path,
        summarizer,
        brain_manager,
    )

    service._archive.append(
        session_id="session-1",
        role="user",
        content="Test compression failure.",
        timestamp=datetime(
            2026,
            8,
            20,
            10,
            0,
            tzinfo=timezone.utc,
        ),
    )

    with pytest.raises(RuntimeError):
        service.consolidate_period(
            date(2026, 8, 20)
        )

    assert brain_manager.active_id() == "qwen"

