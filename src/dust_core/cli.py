from .core import DUSTCore
from .inference import InferenceMode
from datetime import date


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

            if prompt.startswith("/compress-date "):
                date_text = prompt[len("/compress-date "):].strip()

                try:
                    period_date = date.fromisoformat(date_text)
                except ValueError:
                    print(
                        "DUST ERROR: Use /compress-date YYYY-MM-DD"
                    )
                    continue

                try:
                    memory = self.core.compress_conversation_date(
                        period_date
                    )

                    print(
                        f"✓ Conversation memory created for "
                        f"{period_date.isoformat()}."
                    )

                    print(
                        f"Compressed units: {len(memory)}"
                    )

                    for unit in memory:
                        print(
                            f"[{unit.order}] {unit.summary}"
                        )

                except (ValueError, RuntimeError) as exc:
                    print(f"DUST ERROR: {exc}")

                continue

            if prompt.startswith("/recompress-date "):
                date_text = prompt[len("/recompress-date "):].strip()

                try:
                    period_date = date.fromisoformat(date_text)
                except ValueError:
                    print(
                        "DUST ERROR: Use /recompress-date YYYY-MM-DD"
                    )
                    continue

                try:
                    memory = self.core.recompress_conversation_date(
                        period_date
                    )

                    print(
                        f"✓ Conversation memory recompressed for "
                        f"{period_date.isoformat()}."
                    )

                    print(
                        f"Compressed units: {len(memory)}"
                    )

                    for unit in memory:
                        print(
                            f"[{unit.order}] {unit.summary}"
                        )

                except (ValueError, RuntimeError) as exc:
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
                clean_response = response.lstrip()

                while clean_response.startswith("DUST:"):
                 clean_response = clean_response[len("DUST:"):].lstrip()

                print(f"DUST: {clean_response}")
            except RuntimeError as exc:
                print(f"DUST ERROR: {exc}")