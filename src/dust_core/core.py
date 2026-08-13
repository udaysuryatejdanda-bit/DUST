from .runtime import RuntimeState
from .config import DUSTConfig
from .platform import Platform


class DUSTCore:
    """Core engine for DUST."""

    def __init__(self, platform: Platform, config: DUSTConfig):
        self.name = config.name
        self.version = config.version
        self.debug = config.debug
        self.platform = platform
        self.runtime_state = RuntimeState.STOPPED

    def status(self) -> str:
        return "DUST core is operational."

    def platform_name(self) -> str:
        return self.platform.get_platform_name()
    
    def state(self) -> RuntimeState:
        """Return the current DUST runtime state."""
        return self.runtime_state
    
    def start(self) -> None:
        """Start the DUST runtime."""
        if self.runtime_state != RuntimeState.STOPPED:
            raise RuntimeError(
                "DUST can only start from the STOPPED state."
            )

        self.runtime_state = RuntimeState.STARTING
        self.runtime_state = RuntimeState.RUNNING

    def stop(self) -> None:
        """Stop the DUST runtime."""
        if self.runtime_state != RuntimeState.RUNNING:
            raise RuntimeError(
                "DUST can only stop from the RUNNING state."
            )

        self.runtime_state = RuntimeState.STOPPING
        self.runtime_state = RuntimeState.STOPPED
    