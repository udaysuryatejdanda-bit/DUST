from .platform import Platform


class DUSTCore:
    """Core engine for DUST."""

    def __init__(self, platform: Platform):
        self.name = "DUST"
        self.platform = platform

    def status(self):
        return "DUST core is operational."

    def platform_name(self) -> str:
        return self.platform.get_platform_name()