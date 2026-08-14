from .components import Component
from .component_errors import ComponentFailure

class ComponentManager:
    """Manage the lifecycle of DUST runtime components."""

    def __init__(self):
        self._components: dict[str, Component] = {}

    def register(self, component: Component) -> None:
        """Register a component by its unique name."""
        if component.name in self._components:
            raise ValueError(
                f"Component '{component.name}' is already registered."
            )

        self._components[component.name] = component

    def get(self, name: str) -> Component:
        """Return a registered component by name."""
        try:
            return self._components[name]
        except KeyError as exc:
            raise KeyError(
                f"Component '{name}' is not registered."
            ) from exc

    def start_all(self) -> None:
        """Start all registered components and roll back on failure."""
        started_components: list[Component] = []

        for component in self._components.values():
            try:
                component.start()
                started_components.append(component)
            except Exception as exc:
                for started_component in reversed(started_components):
                    try:
                        started_component.stop()
                    except Exception:
                        pass

                raise ComponentFailure(
                    component_name=component.name,
                    message=str(exc),
                ) from exc

    def stop_all(self) -> None:
        """Stop all registered components."""
        for component in reversed(tuple(self._components.values())):
            component.stop()