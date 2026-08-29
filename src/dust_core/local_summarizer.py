from .conversation_summarizer import ConversationSummarizer
from .brain_manager import BrainManager


class LocalConversationSummarizer:
    """Compress conversation using the currently selected DUST brain."""

    def __init__(self, brain_manager: BrainManager):
        self._brain_manager = brain_manager
        self._summarizer = ConversationSummarizer(
            self._generate,
        )

    def _generate(self, prompt: str, mode):
        """Generate compression output using the active brain."""
        return self._brain_manager.generate(
            prompt,
            mode,
            num_predict=2048,
        )

    def summarize(
        self,
        period_date,
        messages,
    ):
        """Summarize archived conversation."""
        return self._summarizer.summarize(
            period_date,
            messages,
        )