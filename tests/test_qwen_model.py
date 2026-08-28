from unittest.mock import patch

from dust_core.inference import InferenceMode
from dust_core.qwen_model import QwenModel


def test_qwen_model_adapter():
    model = QwenModel("qwen3:8b-q4_K_M")

    assert model.name == "qwen3:8b-q4_K_M"

def test_qwen_model_inference_modes():
    model = QwenModel("qwen3:8b-q4_K_M")

    with patch("dust_core.qwen_model.ollama.generate") as mock_generate:
        mock_generate.return_value.response = "test response"

        model.generate("Hello", InferenceMode.NORMAL)

        mock_generate.assert_called_once_with(
            model="qwen3:8b-q4_K_M",
            prompt="Hello",
            think=False,
            stream=False,
        )

        mock_generate.reset_mock()

        model.generate("Think deeply", InferenceMode.DEEP)

        mock_generate.assert_called_once_with(
            model="qwen3:8b-q4_K_M",
            prompt="Think deeply",
            think=True,
            stream=False,
        )

def test_qwen_model_strips_deep_reasoning_from_response():
    model = QwenModel("qwen3:8b-q4_K_M")

    with patch("dust_core.qwen_model.ollama.generate") as mock_generate:
        mock_generate.return_value.response = (
            "internal reasoning here\n"
            "</think>\n\n"
            "Final answer"
        )

        result = model.generate(
            "Think deeply",
            InferenceMode.DEEP,
        )

        assert result == "Final answer"