from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from .conversation_archive import ConversationArchive, IST


class ConversationConsolidator:
    """Determine which archived conversation days are ready for consolidation."""

    CONSOLIDATION_TIME = time(1, 0)

    def __init__(
        self,
        archive: ConversationArchive,
        timezone: ZoneInfo = IST,
    ) -> None:
        self._archive = archive
        self._timezone = timezone

    def eligible_periods(
        self,
        now: datetime | None = None,
    ) -> tuple[date, ...]:
        """Return archived calendar days eligible for consolidation."""

        now = now or datetime.now(self._timezone)

        if now.tzinfo is None:
            raise ValueError(
                "Current time must be timezone-aware."
            )

        local_now = now.astimezone(self._timezone)

        if local_now.timetz().replace(
            tzinfo=None
        ) < self.CONSOLIDATION_TIME:
            return ()

        current_date = local_now.date()

        return tuple(
            period
            for period in self._archive.list_dates()
            if period < current_date
        )

    def is_period_eligible(
        self,
        period_date: date,
        now: datetime | None = None,
    ) -> bool:
        """Return whether one archived day is eligible for consolidation."""

        return period_date in self.eligible_periods(now)