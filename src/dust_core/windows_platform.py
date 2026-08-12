from .platform import Platform


class WindowsPlatform(Platform):
    """Windows implementation of the DUST platform interface."""

    def get_platform_name(self) -> str:
        return "Windows"