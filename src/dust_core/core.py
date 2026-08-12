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