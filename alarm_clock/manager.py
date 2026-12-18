"""Thread-safe alarm operations and due-alarm calculation."""

from datetime import datetime, timedelta
from threading import RLock

from .alarm import Alarm


class AlarmManager:
    """Owns alarms and protects shared state used by the scheduler and CLI."""

    def __init__(self) -> None:
        self._alarms: dict[str, Alarm] = {}
        self._ringing: set[str] = set()
        self._lock = RLock()

    def add(self, alarm: Alarm) -> Alarm:
        with self._lock:
            if alarm.id in self._alarms:
                raise ValueError(f"Alarm ID already exists: {alarm.id}")
            self._alarms[alarm.id] = alarm
            return alarm

    def list_alarms(self) -> list[Alarm]:
        with self._lock:
            return sorted(self._alarms.values(), key=lambda item: (item.alarm_time, item.id))

    def delete(self, alarm_id: str) -> bool:
        with self._lock:
            removed = self._alarms.pop(alarm_id, None)
            self._ringing.discard(alarm_id)
            return removed is not None

    def get(self, alarm_id: str) -> Alarm | None:
        with self._lock:
            return self._alarms.get(alarm_id)

    def due_alarms(self, now: datetime) -> list[Alarm]:
        """Return alarms that should ring at `now`, marking them as triggered.

        The scheduler checks frequently, so the comparison uses a one-minute
        window. A per-day marker prevents repeated triggering within that minute.
        """
        triggered: list[Alarm] = []
        with self._lock:
            for alarm in self._alarms.values():
                if alarm.id in self._ringing:
                    continue

                if alarm.snooze_until is not None:
                    if now >= alarm.snooze_until:
                        alarm.snooze_until = None
                        self._ringing.add(alarm.id)
                        triggered.append(alarm)
                    continue

                if not alarm.enabled:
                    continue

                scheduled = datetime.combine(now.date(), alarm.alarm_time)
                if scheduled <= now < scheduled + timedelta(minutes=1):
                    if alarm.last_triggered_date == now.date():
                        continue
                    alarm.last_triggered_date = now.date()
                    self._ringing.add(alarm.id)
                    triggered.append(alarm)
                    if not alarm.repeat_daily:
                        alarm.enabled = False

        return triggered

    def snooze(self, alarm_id: str, minutes: int, now: datetime | None = None) -> datetime:
        if minutes < 1 or minutes > 60:
            raise ValueError("Snooze duration must be between 1 and 60 minutes.")
        with self._lock:
            alarm = self._alarms.get(alarm_id)
            if alarm is None:
                raise KeyError(f"No alarm found with ID {alarm_id}.")
            if alarm_id not in self._ringing:
                raise ValueError("That alarm is not currently ringing.")
            alarm.snooze_until = (now or datetime.now()) + timedelta(minutes=minutes)
            self._ringing.discard(alarm_id)
            return alarm.snooze_until

    def stop(self, alarm_id: str) -> bool:
        with self._lock:
            if alarm_id not in self._ringing:
                return False
            self._ringing.remove(alarm_id)
            alarm = self._alarms.get(alarm_id)
            if alarm is not None:
                alarm.snooze_until = None
            return True

    def ringing_alarms(self) -> list[Alarm]:
        with self._lock:
            return [self._alarms[key] for key in self._ringing if key in self._alarms]
