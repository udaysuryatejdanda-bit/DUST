from dataclasses import dataclass
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import uuid


IST = ZoneInfo("Asia/Kolkata")


@dataclass(frozen=True)
class ArchivedMessage:
    """A raw conversation message preserved for later consolidation."""

    message_id: str
    session_id: str
    timestamp: datetime
    role: str
    content: str
    period_date: date


class ConversationArchive:
    """Persist raw DUST conversation messages locally."""

    def __init__(
        self,
        path: Path,
        timezone: ZoneInfo = IST,
    ) -> None:
        self._path = path
        self._timezone = timezone

    @property
    def path(self) -> Path:
        """Return the raw conversation archive path."""
        return self._path

    def append(
        self,
        session_id: str,
        role: str,
        content: str,
        timestamp: datetime | None = None,
    ) -> ArchivedMessage:
        """Append one raw conversation message to the archive."""
        if not session_id.strip():
            raise ValueError("Session ID cannot be empty.")

        if not role.strip():
            raise ValueError("Message role cannot be empty.")

        if not content.strip():
            raise ValueError("Message content cannot be empty.")

        timestamp = timestamp or datetime.now(IST)

        if timestamp.tzinfo is None:
            raise ValueError(
                "Conversation timestamp must be timezone-aware."
            )

        local_timestamp = timestamp.astimezone(self._timezone)

        message = ArchivedMessage(
            message_id=str(uuid.uuid4()),
            session_id=session_id.strip(),
            timestamp=local_timestamp,
            role=role.strip(),
            content=content,
            period_date=local_timestamp.date(),
        )

        self._write_message(message)

        return message

    def get_for_date(
        self,
        period_date: date,
    ) -> tuple[ArchivedMessage, ...]:
        """Return all raw messages belonging to a calendar day."""
        if not self._path.exists():
            return ()

        messages = []

        with self._path.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                payload = json.loads(line)

                if payload["period_date"] != period_date.isoformat():
                    continue

                messages.append(
                    self._deserialize(payload)
                )

        return tuple(messages)

    def list_dates(self) -> tuple[date, ...]:
        """Return all calendar days represented in the archive."""
        if not self._path.exists():
            return ()

        dates: set[date] = set()

        with self._path.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                payload = json.loads(line)
                dates.add(
                    date.fromisoformat(
                        payload["period_date"]
                    )
                )

        return tuple(sorted(dates))

    def _write_message(
        self,
        message: ArchivedMessage,
    ) -> None:
        """Append one serialized message to local storage."""
        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "message_id": message.message_id,
            "session_id": message.session_id,
            "timestamp": message.timestamp.isoformat(),
            "role": message.role,
            "content": message.content,
            "period_date": message.period_date.isoformat(),
        }

        with self._path.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                )
            )
            file.write("\n")

    def _deserialize(
        self,
        payload: dict,
    ) -> ArchivedMessage:
        """Deserialize a raw archived message."""
        timestamp = datetime.fromisoformat(
            payload["timestamp"]
        )

        return ArchivedMessage(
            message_id=payload["message_id"],
            session_id=payload["session_id"],
            timestamp=timestamp,
            role=payload["role"],
            content=payload["content"],
            period_date=date.fromisoformat(
                payload["period_date"]
            ),
        )