from __future__ import annotations

import hashlib
import re

from .memory import MemoryRecord
from .memory_service import MemoryService


_SENSITIVE_TERMS = (
    "password",
    "passcode",
    "api key",
    "api_token",
    "token",
    "otp",
    "one time password",
    "secret",
    "private key",
    "seed phrase",
    "credit card",
    "card number",
    "cvv",
)

_FAVORITE_PATTERN = re.compile(
    r"^\s*my\s+favorite\s+"
    r"(?P<subject>[a-zA-Z0-9 _-]+?)"
    r"\s+is\s+"
    r"(?P<value>.+?)\s*[.!?]?\s*$",
    re.IGNORECASE,
)

_MY_PATTERN = re.compile(
    r"^\s*my\s+"
    r"(?P<subject>[a-zA-Z0-9 _-]+?)"
    r"\s+is\s+"
    r"(?P<value>.+?)\s*[.!?]?\s*$",
    re.IGNORECASE,
)

_PREFER_PATTERN = re.compile(
    r"^\s*i\s+prefer\s+"
    r"(?P<value>.+?)\s*[.!?]?\s*$",
    re.IGNORECASE,
)

_REMEMBER_PATTERN = re.compile(
    r"^\s*remember(?:\s+that)?\s+"
    r"(?P<fact>.+?)\s*[.!?]?\s*$",
    re.IGNORECASE,
)


class AutomaticMemoryCapture:
    """Capture conservative, durable facts from user messages."""

    SOURCE = "automatic_memory_capture"

    def __init__(self, memory_service: MemoryService):
        self._memory_service = memory_service

    def capture(
        self,
        message: str,
    ) -> tuple[MemoryRecord, ...]:
        """Extract and persist durable memories from one user message."""
        if not message.strip():
            return ()

        if self._contains_sensitive_data(message):
            return ()

        extracted = self._extract(message)

        if extracted is None:
            return ()

        key, value, category = extracted

        record = self._memory_service.remember(
            key=key,
            value=value,
            category=category,
            source=self.SOURCE,
        )

        self._memory_service.save()

        return (record,)

    @classmethod
    def _extract(
        cls,
        message: str,
    ) -> tuple[str, str, str] | None:
        match = _FAVORITE_PATTERN.match(message)

        if match is not None:
            subject = cls._normalize_subject(
                match.group("subject")
            )
            value = cls._clean_value(
                match.group("value")
            )

            if subject and value:
                return (
                    f"favorite_{subject}",
                    value,
                    "preference",
                )

        match = _MY_PATTERN.match(message)

        if match is not None:
            subject = cls._normalize_subject(
                match.group("subject")
            )
            value = cls._clean_value(
                match.group("value")
            )

            if subject and value:
                return (
                    subject,
                    value,
                    "user_fact",
                )

        match = _PREFER_PATTERN.match(message)

        if match is not None:
            value = cls._clean_value(
                match.group("value")
            )

            if value:
                key = (
                    "preference_"
                    + hashlib.sha256(
                        value.lower().encode("utf-8")
                    ).hexdigest()[:12]
                )

                return (
                    key,
                    value,
                    "preference",
                )

        match = _REMEMBER_PATTERN.match(message)

        if match is not None:
            fact = cls._clean_value(
                match.group("fact")
            )

            if fact:
                key = (
                    "fact_"
                    + hashlib.sha256(
                        fact.lower().encode("utf-8")
                    ).hexdigest()[:12]
                )

                return (
                    key,
                    fact,
                    "user_fact",
                )

        return None

    @staticmethod
    def _normalize_subject(
        subject: str,
    ) -> str:
        return "_".join(
            subject.strip().lower().split()
        )

    @staticmethod
    def _clean_value(
        value: str,
    ) -> str:
        return value.strip().rstrip(".!? ")

    @staticmethod
    def _contains_sensitive_data(
        message: str,
    ) -> bool:
        lowered = message.lower()

        return any(
            term in lowered
            for term in _SENSITIVE_TERMS
        )