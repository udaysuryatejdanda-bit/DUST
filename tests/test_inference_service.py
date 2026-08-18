from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.inference import InferenceMode
from dust_core.inference_service import InferenceService


def test_inference_service_forwards_request():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "test response"

    service = InferenceService(ai)

    response = service.ask(
        "Hello",
        InferenceMode.NORMAL,
    )

    ai.generate.assert_called_once()

    contextual_prompt = ai.generate.call_args.args[0]
    mode = ai.generate.call_args.args[1]

    assert "You are DUST." in contextual_prompt
    assert "qwen3:8b-q4_K_M" in contextual_prompt
    assert "temporary and replaceable" in contextual_prompt
    assert "Current conversation:" in contextual_prompt
    assert "User: Hello" in contextual_prompt
    assert "Respond to the latest user message as DUST." in contextual_prompt
    assert mode == InferenceMode.NORMAL


from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.identity import DUSTIdentity
from dust_core.inference import InferenceMode
from dust_core.inference_service import InferenceService


def test_inference_service_uses_dust_identity():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "I'm DUST."

    identity = DUSTIdentity()

    service = InferenceService(
        ai,
        identity,
    )

    response = service.ask("What is your name?")

    assert response == "I'm DUST."

    ai.generate.assert_called_once()

    contextual_prompt = ai.generate.call_args.args[0]

    assert "You are DUST." in contextual_prompt
    assert "qwen3:8b-q4_K_M" in contextual_prompt
    assert "temporary and replaceable" in contextual_prompt
    assert "What is your name?" in contextual_prompt

    assert ai.generate.call_args.args[1] == InferenceMode.NORMAL

from dust_core.runtime import RuntimeState
from dust_core.self_awareness import DUSTSelfState
from dust_core.self_state_provider import SelfStateProvider

def test_inference_service_uses_self_state():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "I am DUST."

    state = DUSTSelfState.from_runtime(
        identity_name="DUST",
        platform="Windows",
        runtime_state=RuntimeState.RUNNING,
        current_model="qwen3:8b-q4_K_M",
        backend="Ollama",
    )

    provider = SelfStateProvider(lambda: state)

    service = InferenceService(
        ai,
        self_state_provider=provider,
    )

    service.ask("What are your current capabilities?")

    contextual_prompt = ai.generate.call_args.args[0]

    assert "Authoritative DUST self-state:" in contextual_prompt
    assert "Identity: DUST" in contextual_prompt
    assert "Runtime state: running" in contextual_prompt
    assert "Current model: qwen3:8b-q4_K_M" in contextual_prompt
    assert "Model backend: Ollama" in contextual_prompt
    assert "Conversation memory: UNAVAILABLE" in contextual_prompt
    assert "Persistent memory: UNAVAILABLE" in contextual_prompt
    assert "Web access: UNAVAILABLE" in contextual_prompt
    assert "Tools: UNAVAILABLE" in contextual_prompt
    assert "Voice: UNAVAILABLE" in contextual_prompt
    assert "Model switching: UNAVAILABLE" in contextual_prompt
    assert "What are your current capabilities?" in contextual_prompt

def test_inference_service_preserves_conversation_context():
    ai = Mock(spec=AIComponent)
    ai.generate.side_effect = [
        "Nice to meet you, Surya.",
        "Your name is Surya.",
    ]

    service = InferenceService(ai)

    first_response = service.ask("My name is Surya.")
    second_response = service.ask("What is my name?")

    assert first_response == "Nice to meet you, Surya."
    assert second_response == "Your name is Surya."

    assert ai.generate.call_count == 2

    second_prompt = ai.generate.call_args_list[1].args[0]

    assert "User: My name is Surya." in second_prompt
    assert "DUST: Nice to meet you, Surya." in second_prompt
    assert "User: What is my name?" in second_prompt

def test_new_inference_service_has_fresh_conversation():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "response"

    service = InferenceService(ai)

    service.ask("My name is Surya.")

    history = service.conversation.history()

    assert len(history) == 2
    assert history[0].role == "user"
    assert history[0].content == "My name is Surya."
    assert history[1].role == "assistant"
    assert history[1].content == "response"


def test_conversation_can_be_cleared():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "response"

    service = InferenceService(ai)

    service.ask("My name is Surya.")

    assert service.conversation.history()

    service.conversation.clear()

    assert service.conversation.history() == ()
    assert service.conversation.format_for_model() == ""