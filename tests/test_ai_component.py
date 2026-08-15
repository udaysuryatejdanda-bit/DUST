from dust_core.ai_component import AIComponent
from dust_core.component_health import ComponentHealth
from dust_core.model import Model


class FakeModel(Model):
    @property
    def name(self) -> str:
        return "fake-model"

    def generate(self, prompt: str) -> str:
        return f"Fake response to: {prompt}"


def test_ai_component():
    ai = AIComponent(FakeModel())

    assert ai.name == "ai"
    assert ai.health == ComponentHealth.STOPPED

    ai.start()

    assert ai.health == ComponentHealth.RUNNING
    assert ai.generate("Hello") == "Fake response to: Hello"

    ai.stop()

    assert ai.health == ComponentHealth.STOPPED

from dust_core.component_manager import ComponentManager


def test_ai_component_with_component_manager():
    manager = ComponentManager()
    ai = AIComponent(FakeModel())

    manager.register(ai)

    assert manager.get("ai") is ai
    assert ai.health == ComponentHealth.STOPPED

    manager.start_all()

    assert ai.health == ComponentHealth.RUNNING
    assert ai.generate("Hello") == "Fake response to: Hello"

    manager.stop_all()

    assert ai.health == ComponentHealth.STOPPED