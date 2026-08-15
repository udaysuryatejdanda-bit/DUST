from dust_core.model import Model


class FakeModel(Model):
    @property
    def name(self) -> str:
        return "fake-model"

    def generate(self, prompt: str) -> str:
        return f"Fake response to: {prompt}"


def test_model_contract():
    model = FakeModel()

    assert model.name == "fake-model"
    assert model.generate("Hello") == "Fake response to: Hello"