"""Alarm domain model and time validation."""

from dataclasses import dataclass, field
from datetime import date, datetime, time
from uuid import uuid4


@dataclass
class Alarm:
    """Represents one alarm and its recurrence state."""

    alarm_time: time
    repeat_daily: bool = False
    id: str = field(default_factory=lambda: uuid4().hex[:8])
    enabled: bool = True
    last_triggered_date: date | None = None
    snooze_until: datetime | None = None

    @classmethod
    def create(cls, time_string: str, repeat_daily: bool = False) -> "Alarm":
        """Create an alarm from strict 24-hour HH:MM input."""
        try:
            parsed = datetime.strptime(time_string, "%H:%M").time()
        except ValueError as exc:
            raise ValueError("Invalid time. Use 24-hour HH:MM format, e.g. 07:30.") from exc

        # strptime accepts some non-zero-padded inputs; keep the CLI contract strict.
        if parsed.strftime("%H:%M") != time_string:
            raise ValueError("Invalid time. Use zero-padded HH:MM format, e.g. 07:30.")

        return cls(alarm_time=parsed, repeat_daily=repeat_daily)

    def __str__(self) -> str:
        recurrence = "daily" if self.repeat_daily else "once"
        status = "enabled" if self.enabled else "disabled"
        return f"{self.id} | {self.alarm_time:%H:%M} | {recurrence} | {status}"
