from collections.abc import Callable

from .self_awareness import DUSTSelfState


class SelfStateProvider:
    """Provide the current authoritative DUST self-state."""

    def __init__(self, provider: Callable[[], DUSTSelfState]):
        self._provider = provider

    def get(self) -> DUSTSelfState:
        """Return the latest DUST self-state snapshot."""
        return self._provider()