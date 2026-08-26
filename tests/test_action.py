from dust_core.action import Action, ActionResult


class FakeAction(Action):
    @property
    def name(self) -> str:
        return "fake"

    def execute(self, **kwargs) -> ActionResult:
        return ActionResult(
            success=True,
            message="Action executed.",
            data=kwargs,
        )


def test_action_has_name():
    action = FakeAction()

    assert action.name == "fake"


def test_action_returns_structured_result():
    action = FakeAction()

    result = action.execute(value=42)

    assert isinstance(result, ActionResult)
    assert result.success is True
    assert result.message == "Action executed."
    assert result.data == {"value": 42}