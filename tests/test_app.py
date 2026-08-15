from unittest.mock import Mock, patch

from app import main
from dust_core.core import DUSTCore
from dust_core.runtime import RuntimeState


def test_app_main():
    dust = Mock(spec=DUSTCore)
    dust.state.return_value = RuntimeState.RUNNING

    cli = Mock()

    with patch("app.create_dust", return_value=dust), \
         patch("app.DUSTCLI", return_value=cli):
        main()

    dust.start.assert_called_once()
    cli.run.assert_called_once()
    dust.stop.assert_called_once()