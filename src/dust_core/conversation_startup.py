from datetime import datetime

from .conversation_consolidation_service import (
    ConversationConsolidationService,
)


class ConversationStartup:
    """Run overdue conversation consolidation when DUST starts."""

    def __init__(
        self,
        consolidation_service: ConversationConsolidationService,
    ):
        self._consolidation_service = consolidation_service

    def consolidate_if_due(
        self,
        now: datetime,
    ) -> tuple:
        """Consolidate eligible conversation days at startup."""
        if now.tzinfo is None:
            raise ValueError(
                "Startup time must be timezone-aware."
            )

        return self._consolidation_service.consolidate_eligible(
            now
        )