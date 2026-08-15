from .ai_component import AIComponent
from .inference import InferenceMode


class InferenceService:
    """Public inference interface for DUST."""

    def __init__(self, ai_component: AIComponent):
        self._ai_component = ai_component

    def ask(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response through the configured AI component."""
        return self._ai_component.generate(prompt, mode)