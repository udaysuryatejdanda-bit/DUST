from dust_core.identity import DUSTIdentity


def test_dust_identity():
    identity = DUSTIdentity()

    assert identity.name == "DUST"
    assert identity.backend_is_replaceable is True
    assert identity.current_model == "qwen3:8b-q4_K_M"
    assert identity.model_backend == "Ollama"

    prompt = identity.system_prompt()

    assert "You are DUST." in prompt
    assert "qwen3:8b-q4_K_M" in prompt
    assert "Ollama" in prompt
    assert "temporary and replaceable" in prompt