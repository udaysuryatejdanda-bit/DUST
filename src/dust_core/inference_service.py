from .ai_component import AIComponent
from .identity import DUSTIdentity
from .inference import InferenceMode


class InferenceService:
    """Public inference interface for DUST."""

    def __init__(
        self,
        ai_component: AIComponent,
        identity: DUSTIdentity | None = None,
    ):
        self._ai_component = ai_component
        self._identity = identity or DUSTIdentity()

    @property
    def identity(self) -> DUSTIdentity:
        """Return the identity used by the inference layer."""
        return self._identity

    def ask(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response using DUST's identity context."""
        contextual_prompt = (
            f"{self._identity.system_prompt()}\n\n"
            f"User message:\n{prompt}"
        )

        return self._ai_component.generate(contextual_prompt, mode)