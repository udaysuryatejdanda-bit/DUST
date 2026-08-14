from dust_core.components import Component


class FakeComponent(Component):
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