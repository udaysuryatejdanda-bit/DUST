from .ai_component import AIComponent
from .identity import DUSTIdentity
from .inference import InferenceMode
from .self_state_provider import SelfStateProvider


class InferenceService:
    """Public inference interface for DUST."""

    def __init__(
        self,
        ai_component: AIComponent,
        identity: DUSTIdentity | None = None,
        self_state_provider: SelfStateProvider | None = None,
    ):
        self._ai_component = ai_component
        self._identity = identity or DUSTIdentity()
        self._self_state_provider = self_state_provider

    @property
    def identity(self) -> DUSTIdentity:
        """Return the identity used by the inference layer."""
        return self._identity

    def ask(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response using DUST's identity and self-state."""
        contextual_prompt = (
            f"{self._identity.system_prompt()}\n\n"
        )

        if self._self_state_provider is not None:
            self_state = self._self_state_provider.get()

            contextual_prompt += (
                "Authoritative DUST self-state:\n"
                f"{self_state.describe()}\n\n"
            )

        contextual_prompt += (
            f"User message:\n{prompt}"
        )

        return self._ai_component.generate(
            contextual_prompt,
            mode,
        )

    def set_self_state_provider(
        self,
        provider: SelfStateProvider,
    ) -> None:
        """Attach the authoritative DUST self-state provider."""
        self._self_state_provider = provider