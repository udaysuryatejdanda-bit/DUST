from .core import DUSTCore
from .inference import InferenceMode


class DUSTCLI:
    """Interactive command-line interface for DUST."""

    def __init__(self, core: DUSTCore):
        self.core = core
        self.mode = InferenceMode.NORMAL

    def _initialize_primary_user(self) -> None:
        """Initialize the primary user for a fresh DUST installation."""
        print("DUST first-run initialization.")
        print("This installation does not have a primary user yet.")

        while True:
            name = input("Primary user name: ").strip()

            if not name:
                print("Primary user name cannot be empty.")
                continue

            confirmation = input(
                f'Confirm primary user "{name}"? [yes/no]: '
            ).strip().lower()

            if confirmation == "yes":
                self.core.initialize_primary_user(name)
                print(
                    f"Primary user established: {name}"
                )
                return

            if confirmation == "no":
                print("Let's try again.")
                continue

            print("Please answer yes or no.")

    def run(self) -> None:
        """Run the interactive DUST command loop."""
        if self.core.needs_ownership_initialization():
            self._initialize_primary_user()
            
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

            if prompt == "/switch super saiyan":
                try:
                    active_model = self.core.switch_brain("qwythos")
                    print(
                        "⚡ Entering Super Saiyan mode. "
                        f"Active brain: {active_model}"
                    )
                except (KeyError, RuntimeError) as exc:
                    print(f"DUST ERROR: {exc}")

                continue

            if prompt == "/switch base":
                try:
                    active_model = self.core.switch_brain("qwen")
                    print(f"DUST mode: BASE | Active brain: {active_model}")
                except (KeyError, RuntimeError) as exc:
                    print(f"DUST ERROR: {exc}")

                continue

            if prompt == "/brain-status":
                try:
                    state = self.core.self_state()
                    print(f"Active model: {state.current_model}")
                    print(f"Backend: {state.backend}")
                except RuntimeError as exc:
                    print(f"DUST ERROR: {exc}")

                continue

            if not prompt.strip():
                continue

            try:
                response = self.core.ask(prompt, self.mode)
                print(f"DUST: {response}")
            except RuntimeError as exc:
                print(f"DUST ERROR: {exc}")