import pytest

from dust_core.brain_manager import BrainManager
from dust_core.model import Model


class FakeModel(Model):
    def __init__(self, model_name: str):
        self._model_name = model_name

    @property
    def name(self) -> str:
        return self._model_name

    def generate(self, prompt, mode=None) -> str:
        return f"{self._model_name}: {prompt}"


def test_registers_brain_and_sets_first_brain_active():
    manager = BrainManager()
    qwen = FakeModel("qwen")

    manager.register("qwen", qwen)

    assert manager.list_available() == ("qwen",)
    assert manager.active_id() == "qwen"
    assert manager.active() is qwen


def test_registers_multiple_brains():
    manager = BrainManager()

    qwen = FakeModel("qwen")
    qwythos = FakeModel("qwythos")

    manager.register("qwen", qwen)
    manager.register("qwythos", qwythos)

    assert manager.list_available() == ("qwen", "qwythos")


def test_switches_active_brain():
    manager = BrainManager()

    qwen = FakeModel("qwen")
    qwythos = FakeModel("qwythos")

    manager.register("qwen", qwen)
    manager.register("qwythos", qwythos)

    selected = manager.switch_to("qwythos")

    assert selected is qwythos
    assert manager.active_id() == "qwythos"
    assert manager.active() is qwythos


def test_cannot_register_duplicate_brain():
    manager = BrainManager()

    manager.register("qwen", FakeModel("qwen"))

    with pytest.raises(ValueError):
        manager.register("qwen", FakeModel("another-qwen"))


def test_cannot_switch_to_unknown_brain():
    manager = BrainManager()

    manager.register("qwen", FakeModel("qwen"))

    with pytest.raises(KeyError):
        manager.switch_to("qwythos")


def test_get_returns_requested_brain():
    manager = BrainManager()

    qwythos = FakeModel("qwythos")
    manager.register("qwythos", qwythos)

    assert manager.get("qwythos") is qwythos

def test_active_name_returns_model_name():
    manager = BrainManager()

    qwythos = FakeModel("qwythos-9b")
    manager.register("qwythos", qwythos)

    assert manager.active_name() == "qwythos-9b"


def test_generate_uses_active_brain():
    manager = BrainManager()

    qwen = FakeModel("qwen")
    qwythos = FakeModel("qwythos")

    manager.register("qwen", qwen)
    manager.register("qwythos", qwythos)

    assert manager.generate("hello") == "qwen: hello"

    manager.switch_to("qwythos")

    assert manager.generate("hello") == "qwythos: hello"


def test_empty_brain_id_is_rejected():
    manager = BrainManager()

    with pytest.raises(ValueError):
        manager.register("", FakeModel("qwen"))