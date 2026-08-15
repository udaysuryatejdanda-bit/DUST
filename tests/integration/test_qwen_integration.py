import pytest

from dust_core.ai_component import AIComponent
from dust_core.inference import InferenceMode
from dust_core.qwen_model import QwenModel


pytestmark = pytest.mark.integration


def test_qwen_normal_inference():
    ai = AIComponent(QwenModel("qwen3:8b-q4_K_M"))

    ai.start()

    response = ai.generate(
        "In one short sentence, explain what DUST is.",
        InferenceMode.NORMAL,
    )

    assert isinstance(response, str)
    assert response.strip()

    ai.stop()


def test_qwen_deep_inference():
    ai = AIComponent(QwenModel("qwen3:8b-q4_K_M"))

    ai.start()

    response = ai.generate(
        "Explain why a runtime state machine is useful in an AI operating system.",
        InferenceMode.DEEP,
    )

    assert isinstance(response, str)
    assert response.strip()

    ai.stop()