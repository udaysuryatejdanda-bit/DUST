from dust_core.conversation import ConversationSession


def test_conversation_session_stores_messages():
    session = ConversationSession()

    session.add_user("My name is Surya.")
    session.add_assistant("Nice to meet you, Surya.")
    session.add_user("What is my name?")

    history = session.history()

    assert len(history) == 3

    assert history[0].role == "user"
    assert history[0].content == "My name is Surya."

    assert history[1].role == "assistant"
    assert history[1].content == "Nice to meet you, Surya."

    assert history[2].role == "user"
    assert history[2].content == "What is my name?"


def test_conversation_session_formats_history():
    session = ConversationSession()

    session.add_user("My name is Surya.")
    session.add_assistant("Nice to meet you.")
    session.add_user("What is my name?")

    formatted = session.format_for_model()

    assert "User: My name is Surya." in formatted
    assert "DUST: Nice to meet you." in formatted
    assert "User: What is my name?" in formatted


def test_conversation_session_can_clear():
    session = ConversationSession()

    session.add_user("Hello")
    session.clear()

    assert session.history() == ()
    assert session.format_for_model() == ""
    