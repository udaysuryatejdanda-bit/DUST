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

    assert response == "test response"

    ai.generate.assert_called_once_with(
        "Hello",
        InferenceMode.NORMAL,
    ) 