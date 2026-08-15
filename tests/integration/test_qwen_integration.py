import pytest
from dust_core.ai_component import AIComponent
from dust_core.qwen_model import QwenModel


pytestmark = pytest.mark.integration


def test_qwen_real_inference():
    model = QwenModel("qwen3:8b-q4_K_M")

    response = model.generate("Reply with exactly: DUST online")

    assert isinstance(response, str)
    assert response.strip()
    assert "DUST" in response

def test_ai_component_real_inference():
    ai = AIComponent(QwenModel("qwen3:8b-q4_K_M"))

    ai.start()

    response = ai.generate("Reply with exactly: DUST AI online")

    assert isinstance(response, str)
    assert response.strip()
    assert "DUST" in response

    ai.stop()