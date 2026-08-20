from datetime import date, datetime

from .conversation_archive import ConversationArchive
from .conversation_consolidator import ConversationConsolidator
from .conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)
from .local_summarizer import LocalConversationSummarizer
from .conversation_consolidation_store import (
    ConversationConsolidationStore,
)


class ConversationConsolidationService:
    """Consolidate eligible raw conversation days into daily memories."""

    def __init__(
        self,
        archive: ConversationArchive,
        consolidator: ConversationConsolidator,
        summarizer: LocalConversationSummarizer,
        memory_store: ConversationMemoryStore,
        consolidation_store: ConversationConsolidationStore,
):
        self._archive = archive
        self._consolidator = consolidator
        self._summarizer = summarizer
        self._memory_store = memory_store
        self._consolidation_store = consolidation_store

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

    def consolidate_period(
        self,
        period_date: date,
    ) -> DailyConversationMemory:
        """Consolidate one raw conversation day."""
        if self._consolidation_store.contains(period_date):
            existing = self._memory_store.get(period_date)

            if existing is None:
                raise RuntimeError(
                    "Consolidation state is inconsistent."
                )

            return existing

        messages = self._archive.get_for_date(period_date)

        if not messages:
            raise ValueError(
                f"No archived conversation exists for {period_date}."
            )

        memory = self._summarizer.summarize(
            period_date,
            messages,
        )

        self._memory_store.add(memory)
        self._memory_store.save()

        self._consolidation_store.add(period_date)
        self._consolidation_store.save()

        return memory

    def consolidate_eligible(
        self,
        now: datetime | None = None,
    ) -> tuple[DailyConversationMemory, ...]:
        """Consolidate every currently eligible raw conversation day."""
        memories = []

        for period_date in self.eligible_periods(now):
            memory = self.consolidate_period(period_date)
            memories.append(memory)

        return tuple(memories)

    def is_consolidated(self, period_date: date) -> bool:
        """Return whether a day has been consolidated."""
        return self._consolidation_store.contains(period_date)