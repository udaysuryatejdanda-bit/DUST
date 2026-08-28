from typing import Any

from .action import Action, ActionResult
from .brain_manager import BrainManager


class SwitchBrainAction(Action):
    """Switch DUST to a selected reasoning brain."""

    def __init__(self, brain_manager: BrainManager):
        self._brain_manager = brain_manager

    @property
    def name(self) -> str:
        return "switch_brain"

    def execute(self, brain_id: str, **kwargs: Any) -> ActionResult:
        try:
            if self._brain_manager.active_id() == brain_id:
                return ActionResult(
                    success=True,
                    message=f"Brain '{brain_id}' is already active.",
                    data={
                        "active_brain": brain_id,
                        "model": self._brain_manager.active_name(),
                    },
                )
            self._brain_manager.switch_to(brain_id)
        except KeyError as exc:
            return ActionResult(
                success=False,
                message=str(exc),
            )

        active_brain = self._brain_manager.active_id()

        return ActionResult(
            success=True,
            message=f"Brain switched to '{active_brain}'.",
            data={
                "active_brain": active_brain,
                "model": self._brain_manager.active_name(),
            },
        )