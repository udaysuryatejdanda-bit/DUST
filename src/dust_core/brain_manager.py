from .inference import InferenceMode
from .model import Model

class BrainManager(Model):
    """Manage DUST's available reasoning brains."""

    def __init__(self) -> None:
        self._brains: dict[str, Model] = {}
        self._active_brain_id: str | None = None

    @property
    def name(self) -> str:
        """Return the name of the currently active brain."""
        return self.active().name

    def register(self, brain_id: str, model: Model) -> None:
        """Register a reasoning brain."""
        if not brain_id.strip():
            raise ValueError("Brain ID cannot be empty.")

        if brain_id in self._brains:
            raise ValueError(
                f"Brain '{brain_id}' is already registered."
            )

        self._brains[brain_id] = model

        if self._active_brain_id is None:
            self._active_brain_id = brain_id

    def get(self, brain_id: str) -> Model:
        """Return a registered brain."""
        try:
            return self._brains[brain_id]
        except KeyError as exc:
            raise KeyError(
                f"Brain '{brain_id}' is not registered."
            ) from exc

    def list_available(self) -> tuple[str, ...]:
        """Return IDs of all registered brains."""
        return tuple(self._brains.keys())

    def active(self) -> Model:
        """Return the currently active brain."""
        if self._active_brain_id is None:
            raise RuntimeError("No brain is currently active.")

        return self._brains[self._active_brain_id]

    def active_id(self) -> str:
        """Return the ID of the currently active brain."""
        if self._active_brain_id is None:
            raise RuntimeError("No brain is currently active.")

        return self._active_brain_id

    def active_name(self) -> str:
        """Return the model name of the active brain."""
        return self.active().name

    def switch_to(self, brain_id: str) -> Model:
        """Switch DUST to a registered reasoning brain."""
        if brain_id not in self._brains:
            raise KeyError(
                f"Brain '{brain_id}' is not registered."
            )

        self._active_brain_id = brain_id
        return self._brains[brain_id]

    def generate(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
        num_predict: int | None = None,
    ) -> str:
        """Generate a response using the active brain."""
        if num_predict is None:
         return self.active().generate(
        prompt,
        mode,
    )

        return self.active().generate(
          prompt,
           mode,
          num_predict,
)