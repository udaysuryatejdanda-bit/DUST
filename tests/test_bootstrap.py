from dust_core.ai_component import AIComponent
from dust_core.bootstrap import create_dust
from dust_core.inference_service import InferenceService
from dust_core.identity import DUSTIdentity


def test_create_dust():
    dust = create_dust()

    assert dust.status() == "DUST core is operational."
    assert dust.platform_name() == "Windows"


def test_create_dust_has_inference_service():
    dust = create_dust()

    assert isinstance(dust.inference_service, InferenceService)
    assert isinstance(dust.inference_service._ai_component, AIComponent)

def test_create_dust_has_dust_identity():
    dust = create_dust()

    assert isinstance(dust.inference_service.identity, DUSTIdentity)
    assert dust.inference_service.identity.name == "DUST"
    assert (
        dust.inference_service.identity.current_model
        == "qwen3:8b-q4_K_M"
    )
    assert (
        dust.inference_service.identity.model_backend
        == "Ollama"
    )
    assert (
        dust.inference_service.identity.backend_is_replaceable
        is True
    )
    assert dust.inference_service.identity.backend_is_replaceable is True