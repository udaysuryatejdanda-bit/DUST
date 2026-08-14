from dataclasses import dataclass


@dataclass(frozen=True)
class ComponentFailure(Exception):
    """Describe a component startup failure."""

    component_name: str
    message: str

    def __str__(self) -> str:
        return (
            f"Component '{self.component_name}' failed to start: "
            f"{self.message}"
        )