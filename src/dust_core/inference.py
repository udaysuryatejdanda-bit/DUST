from enum import Enum


class InferenceMode(Enum):
    """Control how deeply DUST asks the model to reason."""

    NORMAL = "normal"
    DEEP = "deep"
    