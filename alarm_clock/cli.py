"""Interactive command-line interface."""

import logging
import shlex
import sys
from threading import Lock

from .alarm import Alarm
from .manager import AlarmManager
from .scheduler import AlarmScheduler

_print_lock = Lock()


def safe_print(message: str = "") -> None:
    with _print_lock:
        print(message, flush=True)


def notify(alarm: Alarm) -> None:
    # BEL may play a terminal sound depending on terminal settings.
    safe_print(f"\n\a⏰ ALARM: {alarm.alarm_time:%H:%M} (ID: {alarm.id})")
    safe_print("Use 'snooze <id> [minutes]' or 'stop <id>'.")


HELP_TEXT = """Commands:
  add HH:MM [daily]       Create a one-time or daily alarm
  list                    Show all alarms
  delete <id>             Delete an alarm
  snooze <id> [minutes]   Snooze a ringing alarm (default: 5 minutes)
  stop <id>               Stop a ringing alarm
  help                    Show this help
  exit                    Exit the application
"""


class AlarmCLI:
    def __init__(self, manager: AlarmManager | None = None) -> None:
        self.manager = manager or AlarmManager()
        self.scheduler = AlarmScheduler(self.manager, notify)

    def execute(self, raw_command: str) -> bool:
        """Execute one command. Return False when the caller should exit."""
        try:
            parts = shlex.split(raw_command)
        except ValueError as exc:
            safe_print(f"Input error: {exc}")
            return True

        if not parts:
            return True

        command, *args = parts
        try:
            if command == "help":
                safe_print(HELP_TEXT)
            elif command == "add":
                if len(args) not in (1, 2) or (len(args) == 2 and args[1].lower() != "daily"):
                    raise ValueError("Usage: add HH:MM [daily]")
                alarm = self.manager.add(Alarm.create(args[0], len(args) == 2))
                safe_print(f"Alarm created: {alarm}")
            elif command == "list":
                alarms = self.manager.list_alarms()
                if not alarms:
                    safe_print("No alarms configured.")
                else:
                    safe_print("\n".join(str(alarm) for alarm in alarms))
            elif command == "delete":
                self._require_count(args, 1, "delete <id>")
                if self.manager.delete(args[0]):
                    safe_print(f"Deleted alarm {args[0]}.")
                else:
                    safe_print(f"No alarm found with ID {args[0]}.")
            elif command == "snooze":
                if len(args) not in (1, 2):
                    raise ValueError("Usage: snooze <id> [minutes]")
                minutes = int(args[1]) if len(args) == 2 else 5
                until = self.manager.snooze(args[0], minutes)
                safe_print(f"Alarm snoozed until {until:%H:%M:%S}.")
            elif command == "stop":
                self._require_count(args, 1, "stop <id>")
                if self.manager.stop(args[0]):
                    safe_print(f"Alarm {args[0]} stopped.")
                else:
                    safe_print(f"Alarm {args[0]} is not ringing.")
            elif command in {"exit", "quit"}:
                return False
            else:
                safe_print(f"Unknown command: {command}. Type 'help' for commands.")
        except (ValueError, KeyError) as exc:
            safe_print(f"Error: {exc}")
        return True

    @staticmethod
    def _require_count(args: list[str], count: int, usage: str) -> None:
        if len(args) != count:
            raise ValueError(f"Usage: {usage}")

    def run(self) -> None:
        self.scheduler.start()
        safe_print("Python Alarm Clock. Type 'help' for commands.")
        try:
            while True:
                try:
                    command = input("alarm> ")
                except EOFError:
                    break
                if not self.execute(command):
                    break
        except KeyboardInterrupt:
            safe_print("\nShutting down...")
        finally:
            self.scheduler.stop()
            safe_print("Alarm clock stopped.")
