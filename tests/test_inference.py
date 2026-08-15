from dust_core.inference import InferenceMode


def test_inference_modes():
    assert InferenceMode.NORMAL.value == "normal"
    assert InferenceMode.DEEP.value == "deep"