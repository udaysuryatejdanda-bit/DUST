import pytest

from dust_core.qwen_model import QwenModel


pytestmark = pytest.mark.integration


def test_qwen_real_inference():
    model = QwenModel("qwen3:8b-q4_K_M")

    response = model.generate("Reply with exactly: DUST online")

    assert isinstance(response, str)
    assert response.strip()
    assert "DUST" in response