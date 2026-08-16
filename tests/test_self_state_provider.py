from dust_core.runtime import RuntimeState
from dust_core.self_awareness import DUSTSelfState
from dust_core.self_state_provider import SelfStateProvider


def test_self_state_provider_returns_current_state():
    state = DUSTSelfState.from_runtime(
        identity_name="DUST",
        platform="Windows",
        runtime_state=RuntimeState.RUNNING,
        current_model="qwen3:8b-q4_K_M",
        backend="Ollama",
    )

    provider = SelfStateProvider(lambda: state)

    assert provider.get() is state
    