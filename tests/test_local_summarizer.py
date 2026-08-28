from datetime import date, datetime, timezone
from dust_core.brain_manager import BrainManager

from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.conversation_archive import ArchivedMessage
from dust_core.local_summarizer import LocalConversationSummarizer


def test_local_conversation_summarizer_uses_brain_manager():

    ai_component = Mock(spec=AIComponent)

    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Worked on DUST.",'
        '"important_facts":["User is Surya."],'
        '"decisions":["Use offline summarization."],'
        '"open_topics":["Memory retrieval."]}]}'
    )

    brain_manager = BrainManager()

    brain_manager.register(
        "qwythos",
        ai_component,
    )

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    messages = (
        ArchivedMessage(
            message_id="1",
            session_id="session-1",
            timestamp=datetime(
                2026,
                8,
                20,
                10,
                0,
                tzinfo=timezone.utc,
            ),
            role="user",
            content="My name is Surya.",
            period_date=date(2026, 8, 20),
        ),
    )

    memory = summarizer.summarize(
        date(2026, 8, 20),
        messages,
    )

    assert len(memory) == 1
    assert memory[0].summary == "Worked on DUST."
    assert memory[0].important_facts == ("User is Surya.",)

    ai_component.generate.assert_called_once()

def test_local_conversation_summarizer_does_not_need_web():
    ai_component = Mock(spec=AIComponent)

    ai_component.generate.return_value = (
        '{"units":[{"order":1,'
        '"message_start":1,'
        '"message_end":1,'
        '"summary":"Offline summary.",'
        '"important_facts":[],"decisions":[],"open_topics":[]}]}'
    )

    brain_manager = BrainManager()

    brain_manager.register(
        "qwythos",
        ai_component,
    )

    summarizer = LocalConversationSummarizer(
        brain_manager
    )

    messages = (
        ArchivedMessage(
            message_id="1",
            session_id="session-1",
            timestamp=datetime(
                2026,
                8,
                20,
                10,
                0,
                tzinfo=timezone.utc,
            ),
            role="user",
            content="This is local.",
            period_date=date(2026, 8, 20),
        ),
    )

    memory = summarizer.summarize(
        date(2026, 8, 20),
        messages,
    )

    assert len(memory) == 1
    assert memory[0].summary == "Offline summary."