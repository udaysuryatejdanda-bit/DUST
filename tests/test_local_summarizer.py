from datetime import date, datetime, timezone

from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.conversation_archive import ArchivedMessage
from dust_core.local_summarizer import LocalConversationSummarizer


def test_local_conversation_summarizer_uses_ai_component():
    ai_component = Mock(spec=AIComponent)

    ai_component.generate.return_value = (
        '{"summary":"Worked on DUST.",'
        '"important_facts":["User is Surya."],'
        '"decisions":["Use offline summarization."],'
        '"open_topics":["Memory retrieval."]}'
    )

    summarizer = LocalConversationSummarizer(
        ai_component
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

    assert memory.summary == "Worked on DUST."
    assert memory.important_facts == ("User is Surya.",)

    ai_component.generate.assert_called_once()

def test_local_conversation_summarizer_does_not_need_web():
    ai_component = Mock(spec=AIComponent)

    ai_component.generate.return_value = (
        '{"summary":"Offline summary.",'
        '"important_facts":[],"decisions":[],"open_topics":[]}'
    )

    summarizer = LocalConversationSummarizer(
        ai_component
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

    assert memory.summary == "Offline summary."