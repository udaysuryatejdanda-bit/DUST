from .component_health import ComponentHealth
from .components import Component
from .model import Model
from .inference import InferenceMode

class AIComponent(Component):
    """DUST component responsible for AI model interaction."""

    def __init__(self, model: Model):
        super().__init__()
        self.model = model

    @property
    def name(self) -> str:
        return "ai"

    def start(self) -> None:
        self._set_health(ComponentHealth.RUNNING)

    def stop(self) -> None:
        self._set_health(ComponentHealth.STOPPED)

    def generate(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response using the configured model."""
        if self.health != ComponentHealth.RUNNING:
            raise RuntimeError("AI component is not running.")

        return self.model.generate(prompt, mode)