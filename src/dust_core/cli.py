from .core import DUSTCore
from .inference import InferenceMode


class DUSTCLI:
    """Interactive command-line interface for DUST."""

    def __init__(self, core: DUSTCore):
        self.core = core
        self.mode = InferenceMode.NORMAL

    def run(self) -> None:
        """Run the interactive DUST command loop."""
        while True:
            try:
                prompt = input("DUST> ")
            except (EOFError, KeyboardInterrupt):
                print("\nShutting down DUST.")
                break

            if prompt == "/exit":
                print("Shutting down DUST.")
                break

            if prompt == "/clear":
                try:
                    self.core.clear_conversation()
                    print("Conversation cleared.")
                except RuntimeError as exc:
                    print(f"DUST ERROR: {exc}")
                continue

            if prompt == "/normal":
                self.mode = InferenceMode.NORMAL
                print("Inference mode: NORMAL")
                continue

            if prompt == "/deep":
                self.mode = InferenceMode.DEEP
                print("Inference mode: DEEP")
                continue

            if not prompt.strip():
                continue

            try:
                response = self.core.ask(prompt, self.mode)
                print(f"DUST: {response}")
            except RuntimeError as exc:
                print(f"DUST ERROR: {exc}")