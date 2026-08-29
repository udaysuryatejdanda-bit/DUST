from datetime import date, datetime

from .conversation_archive import ConversationArchive
from .conversation_consolidator import ConversationConsolidator
from .conversation_memory import (
    ConversationMemoryStore,
    ConversationMemoryUnit,
)
from .local_summarizer import LocalConversationSummarizer
from .conversation_consolidation_store import (
    ConversationConsolidationStore,
)
from .brain_manager import BrainManager


class ConversationConsolidationService:
    """Consolidate eligible raw conversation days into daily memories."""

    def __init__(
        self,
        archive: ConversationArchive,
        consolidator: ConversationConsolidator,
        summarizer: LocalConversationSummarizer,
        memory_store: ConversationMemoryStore,
        consolidation_store: ConversationConsolidationStore,
        brain_manager: BrainManager,
    ):
        self._archive = archive
        self._consolidator = consolidator
        self._summarizer = summarizer
        self._memory_store = memory_store
        self._consolidation_store = consolidation_store
        self._brain_manager = brain_manager

    @property
    def memory_store(self) -> ConversationMemoryStore:
        """Return the daily conversation memory store."""
        return self._memory_store

    def eligible_periods(
        self,
        now: datetime | None = None,
    ) -> tuple[date, ...]:
        """Return eligible dates that have not yet been consolidated."""
        return tuple(
            period
            for period in self._consolidator.eligible_periods(now)
            if not self._consolidation_store.contains(period)
        )

    def recompress_period(
        self,
        period_date: date,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Recompress one raw conversation day from scratch."""

        messages = self._archive.get_for_date(period_date)

        if not messages:
            raise ValueError(
                f"No archived conversation exists for {period_date}."
            )

        previous_brain_id = self._brain_manager.active_id()

        try:
            self._brain_manager.switch_to("qwythos")

            units = self._summarizer.summarize(
                period_date,
                messages,
            )

        finally:
            self._brain_manager.switch_to(
                previous_brain_id
            )

        self._memory_store.add_units(
            period_date,
            units,
        )
        self._memory_store.save()

        if not self._consolidation_store.contains(period_date):
            self._consolidation_store.add(period_date)
            self._consolidation_store.save()

        return units


    def consolidate_period(
        self,
        period_date: date,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Consolidate one raw conversation day into ordered memories."""

        if self._consolidation_store.contains(period_date):
            existing = self._memory_store.get_units(period_date)

            if not existing:
                raise RuntimeError(
                    "Consolidation state is inconsistent."
                )

            return existing

        messages = self._archive.get_for_date(period_date)

        if not messages:
            raise ValueError(
                f"No archived conversation exists for {period_date}."
            )

        previous_brain_id = self._brain_manager.active_id()

        try:
            self._brain_manager.switch_to("qwythos")

            units = self._summarizer.summarize(
                period_date,
                messages,
            )

        finally:
            self._brain_manager.switch_to(
                previous_brain_id
            )

        self._memory_store.add_units(
            period_date,
            units,
        )
        self._memory_store.save()

        self._consolidation_store.add(period_date)
        self._consolidation_store.save()

        return units

    def consolidate_eligible(
        self,
        now: datetime | None = None,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Consolidate every currently eligible raw conversation day."""

        memories: list[ConversationMemoryUnit] = []

        for period_date in self.eligible_periods(now):
            units = self.consolidate_period(period_date)
            memories.extend(units)

        return tuple(memories)

    def is_consolidated(self, period_date: date) -> bool:
        """Return whether a day has been consolidated."""
        return self._consolidation_store.contains(period_date)