from dust_core.runtime import RuntimeState
from dust_core.self_awareness import DUSTCapabilities, DUSTSelfState


def test_dust_capabilities():
    capabilities = DUSTCapabilities()

    assert capabilities.local_inference is True
    assert capabilities.normal_inference is True
    assert capabilities.deep_inference is True

    assert capabilities.conversation_memory is False
    assert capabilities.persistent_memory is False
    assert capabilities.web_access is False
    assert capabilities.tools is False
    assert capabilities.voice is False
    assert capabilities.model_switching is False


def test_dust_self_state_from_runtime():
    state = DUSTSelfState.from_runtime(
        identity_name="DUST",
        platform="Windows",
        runtime_state=RuntimeState.RUNNING,
        current_model="qwen3:8b-q4_K_M",
        creator_name="D. UDAY SURYA TEJ",
        primary_user="XYZ",
        primary_user_confirmed=True,
        creator_verified=True,
        current_user_is_creator=True,
        backend="Ollama",
    )

    assert state.identity_name == "DUST"
    assert state.platform == "Windows"
    assert state.runtime_state == RuntimeState.RUNNING
    assert state.current_model == "qwen3:8b-q4_K_M"
    assert state.creator_name == "D. UDAY SURYA TEJ"
    assert state.primary_user == "XYZ"
    assert state.primary_user_confirmed is True
    assert state.backend == "Ollama"
    assert state.creator_verified is True
    assert state.current_user_is_creator is True

    description = state.describe()

    assert "Identity: DUST" in description
    assert "Platform: Windows" in description
    assert "Runtime state: running" in description
    assert "Current model: qwen3:8b-q4_K_M" in description
    assert "Creator: D. UDAY SURYA TEJ" in description
    assert "Primary user: XYZ" in description
    assert "Primary user confirmed: True" in description
    assert "Model backend: Ollama" in description

def test_dust_self_state_defaults_to_unverified_creator():
    state = DUSTSelfState()

    assert state.creator_verified is False
    assert state.current_user_is_creator is False