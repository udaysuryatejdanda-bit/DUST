from dust_core.qwen_model import QwenModel


def test_qwen_model_adapter():
    model = QwenModel("qwen3:8b-q4_K_M")

    assert model.name == "qwen3:8b-q4_K_M"