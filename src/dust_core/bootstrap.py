from .ai_component import AIComponent
from .component_manager import ComponentManager
from .config import DUSTConfig
from .core import DUSTCore
from .identity import DUSTIdentity
from .inference_service import InferenceService
from .qwen_model import QwenModel
from .windows_platform import WindowsPlatform


def create_dust() -> DUSTCore:
    """Create a fully configured DUST instance."""
    config = DUSTConfig()
    platform = WindowsPlatform()

    model = QwenModel("qwen3:8b-q4_K_M")
    ai_component = AIComponent(model)
    identity = DUSTIdentity()
    component_manager = ComponentManager()
    component_manager.register(ai_component)

    inference_service = InferenceService(
    ai_component,
    identity,
)

    return DUSTCore(
        platform,
        config,
        inference_service,
        component_manager,
    )