from dust_core.components import Component
from dust_core.component_health import ComponentHealth

class FakeComponent(Component):
    def __init__(self):
        super().__init__()

    @property
    def name(self) -> str:
        return "fake"

    def start(self) -> None:
        pass

    def stop(self) -> None:
        pass


def test_component_contract():
    component = FakeComponent()

    assert component.name == "fake"

    component.start()
    component.stop()

def test_component_contract():
    component = FakeComponent()

    assert component.name == "fake"
    assert component.health == ComponentHealth.STOPPED

    component.start()
    component.stop()

def test_component_health_can_change():
    component = FakeComponent()

    component._set_health(ComponentHealth.RUNNING)

    assert component.health == ComponentHealth.RUNNING

    component._set_health(ComponentHealth.ERROR)

    assert component.health == ComponentHealth.ERROR