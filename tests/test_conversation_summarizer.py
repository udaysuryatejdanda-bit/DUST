from datetime import date, datetime, timezone

import pytest

from dust_core.conversation_archive import ArchivedMessage
from dust_core.conversation_summarizer import ConversationSummarizer


def make_messages():
    return (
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
        ArchivedMessage(
            message_id="2",
            session_id="session-1",
            timestamp=datetime(
                2026,
                8,
                20,
                10,
                1,
                tzinfo=timezone.utc,
            ),
            role="assistant",
            content="Nice to meet you.",
            period_date=date(2026, 8, 20),
        ),
    )


def test_conversation_summarizer_builds_daily_memory():
    expected_response = (
        '{"summary":"Worked on DUST.",'
        '"important_facts":["User is Surya."],'
        '"decisions":["Use offline summarization."],'
        '"open_topics":["Memory retrieval."]}'
    )

    calls = []

    def fake_generate(prompt, mode):
        calls.append((prompt, mode))
        return expected_response

    summarizer = ConversationSummarizer(fake_generate)

    memory = summarizer.summarize(
        date(2026, 8, 20),
        make_messages(),
    )

    assert memory.summary == "Worked on DUST."
    assert memory.important_facts == ("User is Surya.",)
    assert memory.decisions == ("Use offline summarization.",)
    assert memory.open_topics == ("Memory retrieval.",)

    assert len(calls) == 1

    prompt, _mode = calls[0]

    assert "My name is Surya." in prompt
    assert "Nice to meet you." in prompt
    assert "Do not invent facts" in prompt


def test_conversation_summarizer_rejects_empty_period():
    summarizer = ConversationSummarizer(
        lambda _prompt, _mode: "{}"
    )

    with pytest.raises(ValueError):
        summarizer.summarize(
            date(2026, 8, 20),
            (),
        )


def test_conversation_summarizer_rejects_invalid_json():
    summarizer = ConversationSummarizer(
        lambda _prompt, _mode: "not json"
    )

    with pytest.raises(ValueError):
        summarizer.summarize(
            date(2026, 8, 20),
            make_messages(),
        )


def test_conversation_summarizer_rejects_missing_summary():
    summarizer = ConversationSummarizer(
        lambda _prompt, _mode: (
            '{"important_facts":[],"decisions":[],"open_topics":[]}'
        )
    )

    with pytest.raises(ValueError):
        summarizer.summarize(
            date(2026, 8, 20),
            make_messages(),
        )


def test_conversation_summarizer_rejects_invalid_list_field():
    summarizer = ConversationSummarizer(
        lambda _prompt, _mode: (
            '{"summary":"Test",'
            '"important_facts":"not a list",'
            '"decisions":[],"open_topics":[]}'
        )
    )

    with pytest.raises(ValueError):
        summarizer.summarize(
            date(2026, 8, 20),
            make_messages(),
        )


def test_conversation_summarizer_preserves_source_period():
    summarizer = ConversationSummarizer(
        lambda _prompt, _mode: (
            '{"summary":"Test",'
            '"important_facts":[],"decisions":[],"open_topics":[]}'
        )
    )

    messages = make_messages()

    memory = summarizer.summarize(
        date(2026, 8, 20),
        messages,
    )

    assert memory.source_period_start == messages[0].timestamp
    assert memory.source_period_end == messages[-1].timestamp