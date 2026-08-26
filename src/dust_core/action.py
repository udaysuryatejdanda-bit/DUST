from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ActionResult:
    """Result returned by a DUST action."""

    success: bool
    message: str
    data: Any = None


class Action(ABC):
    """Minimal contract for an executable DUST action."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the action's unique name."""
        pass

    @abstractmethod
    def execute(self, **kwargs: Any) -> ActionResult:
        """Execute the action and return a structured result."""
        pass