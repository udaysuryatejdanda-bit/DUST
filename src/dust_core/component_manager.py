from .components import Component
from .component_errors import ComponentFailure
from .component_health import ComponentHealth

class ComponentManager:
    """Manage the lifecycle of DUST runtime components."""

    def __init__(self):
        self._components: dict[str, Component] = {}
        self._last_failure: ComponentFailure | None = None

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

    def last_failure(self) -> ComponentFailure | None:
        """Return the most recent component startup failure."""
        return self._last_failure

    def start_all(self) -> None:
        """Start all registered components and roll back on failure."""
        started_components: list[Component] = []

        for component in self._components.values():
            try:
                component._set_health(ComponentHealth.STARTING)
                component.start()
                component._set_health(ComponentHealth.RUNNING)
                started_components.append(component)

            except Exception as exc:
                component._set_health(ComponentHealth.ERROR)

                for started_component in reversed(started_components):
                    try:
                        started_component.stop()
                        started_component._set_health(ComponentHealth.STOPPED)
                    except Exception:
                        pass

                failure = ComponentFailure(
                    component_name=component.name,
                    message=str(exc),
                )

                self._last_failure = failure

                raise failure from exc

        self._last_failure = None

    def stop_all(self) -> None:
        """Stop all registered components."""
        for component in reversed(tuple(self._components.values())):
            component.stop()
            component._set_health(ComponentHealth.STOPPED)