"""Background scheduler that checks for alarms without blocking the CLI."""

import logging
from datetime import datetime
from threading import Event, Thread
from typing import Callable

from .alarm import Alarm
from .manager import AlarmManager

logger = logging.getLogger(__name__)


class AlarmScheduler:
    def __init__(
        self,
        manager: AlarmManager,
        on_trigger: Callable[[Alarm], None],
        interval_seconds: float = 0.5,
    ) -> None:
        if interval_seconds <= 0:
            raise ValueError("Scheduler interval must be positive.")
        self._manager = manager
        self._on_trigger = on_trigger
        self._interval = interval_seconds
        self._stop_event = Event()
        self._thread: Thread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = Thread(target=self._run, name="alarm-scheduler", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)

    def _run(self) -> None:
        while not self._stop_event.is_set():
            try:
                for alarm in self._manager.due_alarms(datetime.now()):
                    self._on_trigger(alarm)
            except Exception:
                logger.exception("Unexpected error while checking alarms")
            self._stop_event.wait(self._interval)
