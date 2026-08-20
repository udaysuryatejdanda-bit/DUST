from .conversation_summarizer import ConversationSummarizer
from .ai_component import AIComponent


class LocalConversationSummarizer:
    """Run conversation summarization through a local DUST AI component."""

    def __init__(self, ai_component: AIComponent):
        self._ai_component = ai_component
        self._summarizer = ConversationSummarizer(
            self._generate,
        )

    def _generate(self, prompt: str, mode):
        """Generate a response through the local AI component."""
        return self._ai_component.generate(prompt, mode)

    def summarize(
        self,
        period_date,
        messages,
    ):
        """Summarize archived conversation using the local model."""
        return self._summarizer.summarize(
            period_date,
            messages,
        )