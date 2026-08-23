from unittest.mock import Mock

from dust_core.automatic_memory import (
    AutomaticMemoryCapture,
)


def test_automatic_memory_captures_my_fact():
    service = Mock()
    service.remember.return_value = Mock()

    capture = AutomaticMemoryCapture(service)

    records = capture.capture(
        "My DUST test code is POINTBREAK-199999."
    )

    assert len(records) == 1

    service.remember.assert_called_once_with(
        key="dust_test_code",
        value="POINTBREAK-199999",
        category="user_fact",
        source="automatic_memory_capture",
    )

    service.save.assert_called_once()


def test_automatic_memory_captures_favorite():
    service = Mock()
    service.remember.return_value = Mock()

    capture = AutomaticMemoryCapture(service)

    records = capture.capture(
        "My favorite programming language is Python."
    )

    assert len(records) == 1

    service.remember.assert_called_once_with(
        key="favorite_programming_language",
        value="Python",
        category="preference",
        source="automatic_memory_capture",
    )


def test_automatic_memory_captures_preference():
    service = Mock()
    service.remember.return_value = Mock()

    capture = AutomaticMemoryCapture(service)

    records = capture.capture(
        "I prefer dark mode."
    )

    assert len(records) == 1

    call = service.remember.call_args.kwargs

    assert call["value"] == "dark mode"
    assert call["category"] == "preference"


def test_automatic_memory_captures_explicit_remember():
    service = Mock()
    service.remember.return_value = Mock()

    capture = AutomaticMemoryCapture(service)

    records = capture.capture(
        "Remember that DUST is a local-first AI system."
    )

    assert len(records) == 1

    call = service.remember.call_args.kwargs

    assert (
        call["value"]
        == "DUST is a local-first AI system"
    )
    assert call["category"] == "user_fact"


def test_automatic_memory_ignores_normal_chat():
    service = Mock()

    capture = AutomaticMemoryCapture(service)

    assert (
        capture.capture(
            "What is Python?"
        )
        == ()
    )

    service.remember.assert_not_called()
    service.save.assert_not_called()


def test_automatic_memory_rejects_sensitive_data():
    service = Mock()

    capture = AutomaticMemoryCapture(service)

    assert (
        capture.capture(
            "My password is hunter2."
        )
        == ()
    )

    assert (
        capture.capture(
            "My API key is abc123."
        )
        == ()
    )

    service.remember.assert_not_called()
    service.save.assert_not_called()