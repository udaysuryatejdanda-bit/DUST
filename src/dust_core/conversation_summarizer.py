import json
from datetime import date, datetime
from typing import Callable

from .conversation_archive import ArchivedMessage
from .conversation_memory import DailyConversationMemory
from .inference import InferenceMode


class ConversationSummarizer:
    """Create compressed daily conversation memories using a local AI model."""

    def __init__(
        self,
        generate: Callable[[str, InferenceMode], str],
    ):
        self._generate = generate

    def summarize(
        self,
        period_date: date,
        messages: tuple[ArchivedMessage, ...],
    ) -> DailyConversationMemory:
        """Summarize one day's archived conversation."""

        if not messages:
            raise ValueError(
                "Cannot summarize an empty conversation period."
            )

        conversation_text = "\n".join(
            f"{message.role}: {message.content}"
            for message in messages
        )

        prompt = self._build_prompt(
            period_date=period_date,
            conversation_text=conversation_text,
        )

        response = self._generate(
            prompt,
            InferenceMode.NORMAL,
        )

        payload = self._parse_response(response)

        return DailyConversationMemory(
            period_date=period_date,
            summary=payload["summary"],
            important_facts=tuple(
                payload.get("important_facts", ())
            ),
            decisions=tuple(
                payload.get("decisions", ())
            ),
            open_topics=tuple(
                payload.get("open_topics", ())
            ),
            source_period_start=min(
                message.timestamp for message in messages
            ),
            source_period_end=max(
                message.timestamp for message in messages
            ),
        )

    def _build_prompt(
        self,
        period_date: date,
        conversation_text: str,
    ) -> str:
        """Build a strict offline summarization prompt."""
        return (
            "You are the DUST conversation summarizer.\n"
            "Summarize the supplied conversation faithfully.\n"
            "Do not invent facts, events, decisions, or user details.\n"
            "Use only information present in the conversation.\n"
            "Return ONLY valid JSON with this exact structure:\n"
            "{\n"
            '  "summary": "string",\n'
            '  "important_facts": ["string"],\n'
            '  "decisions": ["string"],\n'
            '  "open_topics": ["string"]\n'
            "}\n\n"
            f"Conversation date: {period_date.isoformat()}\n\n"
            "Conversation:\n"
            f"{conversation_text}\n"
        )

    def _parse_response(self, response: str) -> dict:
        """Parse and validate the model's JSON response."""
        try:
            payload = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Conversation summarizer returned invalid JSON."
            ) from exc

        if not isinstance(payload, dict):
            raise ValueError(
                "Conversation summarizer returned a non-object JSON value."
            )

        summary = payload.get("summary")

        if not isinstance(summary, str) or not summary.strip():
            raise ValueError(
                "Conversation summarizer returned an invalid summary."
            )

        for field_name in (
            "important_facts",
            "decisions",
            "open_topics",
        ):
            value = payload.get(field_name, [])

            if not isinstance(value, list):
                raise ValueError(
                    f"Conversation summarizer field "
                    f"'{field_name}' must be a list."
                )

            if not all(
                isinstance(item, str)
                for item in value
            ):
                raise ValueError(
                    f"Conversation summarizer field "
                    f"'{field_name}' must contain only strings."
                )

        return payload