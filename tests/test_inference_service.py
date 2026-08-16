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
    assert "User message:\nHello" in contextual_prompt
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