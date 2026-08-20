from unittest.mock import Mock, patch

from dust_core.cli import DUSTCLI
from dust_core.core import DUSTCore
from dust_core.inference import InferenceMode


def test_cli_normal_and_deep_modes():
    core = Mock(spec=DUSTCore)
    core.needs_ownership_initialization.return_value = False
    core.ask.return_value = "test response"

    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "/deep",
            "Solve this",
            "/normal",
            "Hello",
            "/exit",
        ],
    ):
        with patch("builtins.print"):
            cli.run()

    assert cli.mode == InferenceMode.NORMAL

    assert core.ask.call_count == 2

    core.ask.assert_any_call(
        "Solve this",
        InferenceMode.DEEP,
    )

    core.ask.assert_any_call(
        "Hello",
        InferenceMode.NORMAL,
    )


def test_cli_ignores_empty_input():
    core = Mock(spec=DUSTCore)
    core.needs_ownership_initialization.return_value = False
    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "",
            "   ",
            "/exit",
        ],
    ):
        with patch("builtins.print"):
            cli.run()

    core.ask.assert_not_called()

def test_cli_clear_conversation():
    core = Mock(spec=DUSTCore)
    core.needs_ownership_initialization.return_value = False
    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "/clear",
            "/exit",
        ],
    ):
        with patch("builtins.print") as mock_print:
            cli.run()

    core.clear_conversation.assert_called_once()
    mock_print.assert_any_call("Conversation cleared.")

def test_cli_initializes_primary_user():
    core = Mock(spec=DUSTCore)

    core.needs_ownership_initialization.return_value = True

    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "Alex",
            "yes",
            "/exit",
        ],
    ):
        with patch("builtins.print"):
            cli.run()

    core.initialize_primary_user.assert_called_once_with("Alex")

def test_cli_skips_primary_user_initialization_when_initialized():
    core = Mock(spec=DUSTCore)

    core.needs_ownership_initialization.return_value = False

    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "/exit",
        ],
    ):
        with patch("builtins.print"):
            cli.run()

    core.initialize_primary_user.assert_not_called()

def test_cli_retries_primary_user_confirmation():
    core = Mock(spec=DUSTCore)
    core.needs_ownership_initialization.return_value = True

    cli = DUSTCLI(core)

    with patch(
        "builtins.input",
        side_effect=[
            "Alex",
            "no",
            "Alex",
            "yes",
            "/exit",
        ],
    ):
        with patch("builtins.print"):
            cli.run()

    core.initialize_primary_user.assert_called_once_with("Alex")