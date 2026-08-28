from dust_core.brain_manager import BrainManager
from dust_core.qwen_model import QwenModel
from dust_core.switch_brain_action import SwitchBrainAction


def test_switch_brain_action_switches_brain():
    manager = BrainManager()

    qwen = QwenModel("qwen3:8b-q4_K_M")
    qwythos = QwenModel(
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )

    manager.register("qwen", qwen)
    manager.register("qwythos", qwythos)

    action = SwitchBrainAction(manager)

    result = action.execute(brain_id="qwythos")

    assert result.success is True
    assert result.data["active_brain"] == "qwythos"
    assert result.data["model"] == (
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )


def test_switch_brain_action_rejects_unknown_brain():
    manager = BrainManager()
    manager.register("qwen", QwenModel("qwen3:8b-q4_K_M"))

    action = SwitchBrainAction(manager)

    result = action.execute(brain_id="does-not-exist")

    assert result.success is False
    assert "not registered" in result.message

def test_switch_brain_action_handles_already_active_brain():
    manager = BrainManager()

    qwen = QwenModel("qwen3:8b-q4_K_M")
    manager.register("qwen", qwen)

    action = SwitchBrainAction(manager)

    result = action.execute(brain_id="qwen")

    assert result.success is True
    assert result.data["active_brain"] == "qwen"
    assert result.data["model"] == "qwen3:8b-q4_K_M"
    assert "already active" in result.message