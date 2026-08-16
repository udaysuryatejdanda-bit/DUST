from dataclasses import dataclass

from .runtime import RuntimeState


@dataclass(frozen=True)
class DUSTCapabilities:
    """Capabilities currently available to the DUST system."""

    local_inference: bool = True
    normal_inference: bool = True
    deep_inference: bool = True

    conversation_memory: bool = False
    persistent_memory: bool = False

    web_access: bool = False
    tools: bool = False
    voice: bool = False
    model_switching: bool = False


@dataclass(frozen=True)
class DUSTSelfState:
    """Authoritative snapshot of DUST's current system state."""

    identity_name: str = "DUST"
    platform: str = "Unknown"
    runtime_state: RuntimeState = RuntimeState.STOPPED

    current_model: str = "Unknown"
    backend: str = "Unknown"

    capabilities: DUSTCapabilities = DUSTCapabilities()

    @classmethod
    def from_runtime(
        cls,
        *,
        identity_name: str,
        platform: str,
        runtime_state: RuntimeState,
        current_model: str,
        backend: str,
        capabilities: DUSTCapabilities | None = None,
    ) -> "DUSTSelfState":
        """Create a self-state snapshot from actual DUST runtime values."""
        return cls(
            identity_name=identity_name,
            platform=platform,
            runtime_state=runtime_state,
            current_model=current_model,
            backend=backend,
            capabilities=capabilities or DUSTCapabilities(),
        )

    def describe(self) -> str:
        """Return an authoritative self-description for the model."""
        capabilities = self.capabilities

        def availability(value: bool) -> str:
            return "AVAILABLE" if value else "UNAVAILABLE"

        return (
            f"Identity: {self.identity_name}\n"
            f"Platform: {self.platform}\n"
            f"Runtime state: {self.runtime_state.value}\n"
            f"Current model: {self.current_model}\n"
            f"Model backend: {self.backend}\n"
            f"Local inference: {availability(capabilities.local_inference)}\n"
            f"Normal inference: {availability(capabilities.normal_inference)}\n"
            f"Deep inference: {availability(capabilities.deep_inference)}\n"
            f"Conversation memory: {availability(capabilities.conversation_memory)}\n"
            f"Persistent memory: {availability(capabilities.persistent_memory)}\n"
            f"Web access: {availability(capabilities.web_access)}\n"
            f"Tools: {availability(capabilities.tools)}\n"
            f"Voice: {availability(capabilities.voice)}\n"
            f"Model switching: {availability(capabilities.model_switching)}"
        )