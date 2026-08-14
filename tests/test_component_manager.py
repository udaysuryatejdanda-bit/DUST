import pytest

from dust_core.component_manager import ComponentManager
from dust_core.components import Component


class FakeComponent(Component):
    def __init__(self, component_name: str, log: list[str]):
        super().__init__()
        self._name = component_name
        self.started = False
        self.stopped = False
        self.log = log

    @property
    def name(self) -> str:
        return self._name

    def start(self) -> None:
        self.started = True
        self.log.append(f"start:{self.name}")

    def stop(self) -> None:
        self.stopped = True
        self.log.append(f"stop:{self.name}")

class FailingComponent(Component):
    def __init__(self, component_name: str, log: list[str]):
        super().__init__()
        self._name = component_name
        self.log = log

    @property
    def name(self) -> str:
        return self._name

    def start(self) -> None:
        self.log.append(f"start:{self.name}")
        raise RuntimeError("Startup failed")

    def stop(self) -> None:
        self.log.append(f"stop:{self.name}")

def test_component_manager_register_and_get():
    manager = ComponentManager()
    component = FakeComponent("fake", [])

    manager.register(component)

    assert manager.get("fake") is component


def test_component_manager_rejects_duplicate():
    manager = ComponentManager()
    manager.register(FakeComponent("fake", []))

    with pytest.raises(ValueError):
        manager.register(FakeComponent("fake", []))


def test_component_manager_rejects_unknown():
    manager = ComponentManager()

    with pytest.raises(KeyError):
        manager.get("missing")


def test_component_manager_start_all_and_stop_all():
    manager = ComponentManager()

    log = []

    first = FakeComponent("first", log)
    second = FakeComponent("second", log)

    manager.register(first)
    manager.register(second)

    manager.start_all()
    manager.stop_all()

    assert first.started is True
    assert first.stopped is True
    assert second.started is True
    assert second.stopped is True

def test_component_manager_start_and_stop_order():
    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    second = FakeComponent("second", log)

    manager.register(first)
    manager.register(second)

    manager.start_all()
    manager.stop_all()

    assert log == [
        "start:first",
        "start:second",
        "stop:second",
        "stop:first",
    ]

def test_component_manager_rolls_back_on_start_failure():
    from dust_core.component_errors import ComponentFailure

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    failing = FailingComponent("failing", log)

    manager.register(first)
    manager.register(failing)

    with pytest.raises(ComponentFailure) as exc_info:
        manager.start_all()

    assert exc_info.value.component_name == "failing"
    assert exc_info.value.message == "Startup failed"

    assert log == [
        "start:first",
        "start:failing",
        "stop:first",
    ]

def test_component_manager_last_failure():
    from dust_core.component_errors import ComponentFailure

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    failing = FailingComponent("failing", log)

    manager.register(first)
    manager.register(failing)

    with pytest.raises(ComponentFailure):
        manager.start_all()

    failure = manager.last_failure()

    assert failure is not None
    assert failure.component_name == "failing"
    assert failure.message == "Startup failed"    

def test_component_manager_clears_failure_after_successful_start():
    from dust_core.component_errors import ComponentFailure

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    failing = FailingComponent("failing", log)

    manager.register(first)
    manager.register(failing)

    with pytest.raises(ComponentFailure):
        manager.start_all()

    assert manager.last_failure() is not None

    # Replace the failing component with a working one.
    manager = ComponentManager()
    working_first = FakeComponent("first", log)
    working_second = FakeComponent("second", log)

    manager.register(working_first)
    manager.register(working_second)

    manager.start_all()

    assert manager.last_failure() is None

def test_component_manager_updates_health_on_successful_lifecycle():
    from dust_core.component_health import ComponentHealth

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    second = FakeComponent("second", log)

    manager.register(first)
    manager.register(second)

    assert first.health == ComponentHealth.STOPPED
    assert second.health == ComponentHealth.STOPPED

    manager.start_all()

    assert first.health == ComponentHealth.RUNNING
    assert second.health == ComponentHealth.RUNNING

    manager.stop_all()

    assert first.health == ComponentHealth.STOPPED
    assert second.health == ComponentHealth.STOPPED    

def test_component_manager_updates_health_on_successful_lifecycle():
    from dust_core.component_health import ComponentHealth

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    second = FakeComponent("second", log)

    manager.register(first)
    manager.register(second)

    assert first.health == ComponentHealth.STOPPED
    assert second.health == ComponentHealth.STOPPED

    manager.start_all()

    assert first.health == ComponentHealth.RUNNING
    assert second.health == ComponentHealth.RUNNING

    manager.stop_all()

    assert first.health == ComponentHealth.STOPPED
    assert second.health == ComponentHealth.STOPPED

def test_component_manager_marks_failed_component_as_error():
    from dust_core.component_health import ComponentHealth
    from dust_core.component_errors import ComponentFailure

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    failing = FailingComponent("failing", log)

    manager.register(first)
    manager.register(failing)

    with pytest.raises(ComponentFailure):
        manager.start_all()

    assert first.health == ComponentHealth.STOPPED
    assert failing.health == ComponentHealth.ERROR

def test_component_manager_marks_components_stopped_after_shutdown():
    from dust_core.component_health import ComponentHealth

    manager = ComponentManager()
    log = []

    first = FakeComponent("first", log)
    second = FakeComponent("second", log)

    manager.register(first)
    manager.register(second)

    manager.start_all()
    manager.stop_all()

    assert first.health == ComponentHealth.STOPPED
    assert second.health == ComponentHealth.STOPPED