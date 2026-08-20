from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from dust_core.conversation_consolidation_service import (
    ConversationConsolidationService,
)
from dust_core.conversation_startup import ConversationStartup


def test_startup_runs_consolidation():
    service = Mock(
        spec=ConversationConsolidationService
    )

    service.consolidate_eligible.return_value = ()

    startup = ConversationStartup(service)

    now = datetime(
        2026,
        8,
        21,
        10,
        0,
        tzinfo=timezone.utc,
    )

    result = startup.consolidate_if_due(now)

    assert result == ()

    service.consolidate_eligible.assert_called_once_with(
        now
    )


def test_startup_rejects_naive_time():
    service = Mock(
        spec=ConversationConsolidationService
    )

    startup = ConversationStartup(service)

    naive_now = datetime(
        2026,
        8,
        21,
        10,
        0,
    )

    with pytest.raises(ValueError):
        startup.consolidate_if_due(naive_now)